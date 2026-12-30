"""Cada prueba reproduce un error del bot anterior."""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bot"))
pytest.importorskip("alpaca_trade_api")
import main as bot  # noqa: E402
from comparar import simular  # noqa: E402
from portfolio import Portfolio  # noqa: E402
from risk_manager import RiskManager  # noqa: E402
from strategies import (  # noqa: E402
    MeanReversionStrategy, MomentumBreakoutStrategy, TrendFollowingStrategy)

AHORA = datetime(2026, 11, 10, 15, 31, tzinfo=timezone.utc)


def velas(cierres, minutos=15, fin=AHORA):
    """La última vela termina justo en el último múltiplo de `minutos`."""
    ultimo = pd.Timestamp(fin).floor(f"{minutos}min") - pd.Timedelta(minutes=minutos)
    idx = pd.date_range(end=ultimo, periods=len(cierres), freq=f"{minutos}min")
    c = np.asarray(cierres, float)
    return pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c,
                         "volume": 100.0}, index=idx)


class Api:
    def __init__(self, df=None, posiciones=None, capital=100_000.0):
        self.df, self.pos, self.capital = df, posiciones or {}, capital
        self.compras, self.cierres, self.consultas = [], [], []

    def get_bars(self, s, tf, **k):
        self.consultas.append(k)
        return NS(df=self.df.copy())

    get_crypto_bars = get_bars

    def get_account(self): return NS(equity=str(self.capital))

    def list_positions(self):
        return [NS(symbol=s, qty=q, market_value=0, avg_entry_price=100, unrealized_pl=pl,
                   current_price=90) for s, (q, pl) in self.pos.items()]

    def get_position(self, s):
        if "/" in s:  # así responde Alpaca de verdad
            raise requests.HTTPError("404 Client Error: Not Found for url")
        for p in self.list_positions():
            if p.symbol == s:
                return p
        e = bot.APIError({"message": "position does not exist", "code": 40410000})
        raise e

    def list_orders(self, **k): return []
    def submit_order(self, **k): self.compras.append(k); return NS(filled_avg_price=None)

    def close_position(self, s):
        if "/" in s:
            raise requests.HTTPError("404")
        self.cierres.append(s)


@pytest.fixture(autouse=True)
def archivos(tmp_path, monkeypatch):
    registros = []
    monkeypatch.setattr(bot, "append_trade_log", lambda **k: registros.append(k))
    return registros


def universo():
    return bot.build_universe(MeanReversionStrategy(), MomentumBreakoutStrategy(),
                              TrendFollowingStrategy(20, 100), TrendFollowingStrategy(9, 50))


def procesar(api, agenda=None, now=AHORA, abierta=True, symbol="SPY", pico=None):
    bot.process_symbol(api, Portfolio(api, pico), RiskManager(), symbol, universo()[symbol],
                       agenda or bot.Schedule(), market_open=abierta, now=now)


RUIDO = list(100 + np.sin(np.arange(140)))
CAIDA = [*RUIDO, 90]


def test_compra_cuando_el_precio_cae_mucho():
    api = Api(velas(CAIDA))
    procesar(api)
    assert [c["side"] for c in api.compras] == ["buy"]


def test_usa_la_posicion_real_y_no_una_imaginada():
    # Un pico hace creer a la versión anterior que está en corto, así que al volver
    # al promedio dice EXIT_SHORT aunque la cuenta tenga una compra.
    df, e = velas([*RUIDO, 115, 99]), MeanReversionStrategy()
    assert e.generate_signals(df, "SPY") == "EXIT_SHORT"
    assert e.decide(df, "SPY", held=True) == "HOLD"
    assert e.decide(velas([*RUIDO, 115, 102]), "SPY", held=True) == "EXIT_LONG"


def test_las_estrategias_nunca_venden_en_corto():
    alto = velas([*RUIDO, 130])
    assert MeanReversionStrategy().decide(alto, "SPY", held=False) == "HOLD"
    baja = velas(np.linspace(200, 100, 150), 240)
    assert TrendFollowingStrategy(9, 50).decide(baja, "USO", held=False) == "HOLD"


def test_la_tendencia_sale_aunque_se_haya_perdido_el_cruce():
    baja = velas(np.linspace(200, 100, 150), 240)
    e = TrendFollowingStrategy(9, 50)
    assert e.generate_signals(baja, "USO") == "HOLD"
    assert e.decide(baja, "USO", held=True) == "EXIT_LONG"


def test_bitcoin_pide_volumen():
    df, e = velas([*RUIDO, 120], 60), MomentumBreakoutStrategy()
    assert e.decide(df, "BTC/USD", held=False) == "HOLD"
    df.iloc[-1, df.columns.get_loc("volume")] = 500
    assert e.decide(df, "BTC/USD", held=False) == "LONG"


def test_ignora_la_vela_que_no_ha_cerrado():
    df = velas(CAIDA)
    df.index += pd.Timedelta(minutes=15)  # ahora la caída está en la vela en curso
    api = Api(df)
    procesar(api)
    assert api.compras == []


def test_pide_precios_una_vez_por_vela():
    api, agenda = Api(velas(RUIDO)), bot.Schedule()
    for m in range(14):
        procesar(api, agenda, AHORA + timedelta(minutes=m))
    assert len(api.consultas) == 1
    procesar(api, agenda, AHORA + timedelta(minutes=15))
    assert len(api.consultas) == 2


def test_no_hace_nada_con_la_bolsa_cerrada():
    api = Api(velas(CAIDA))
    procesar(api, abierta=False)
    assert api.consultas == [] and api.compras == []


def test_no_actua_con_una_vela_vieja():
    api = Api(velas(CAIDA, fin=AHORA - timedelta(hours=16)))
    procesar(api)
    assert api.compras == []


def test_reintenta_si_la_descarga_falla():
    api, agenda = Api(velas(CAIDA)), bot.Schedule()
    bien, api.get_bars = api.get_bars, lambda *a, **k: (_ for _ in ()).throw(ConnectionError("x"))
    procesar(api, agenda)
    api.get_bars = bien
    procesar(api, agenda, AHORA + timedelta(minutes=1))
    assert len(api.compras) == 1


def test_el_freno_de_emergencia_permite_vender():
    api = Api(velas([*RUIDO, 115, 102]), {"SPY": (10, 5)}, capital=80_000)
    procesar(api, pico=100_000)
    assert api.cierres == ["SPY"]
    api = Api(velas(CAIDA), capital=80_000)
    procesar(api, pico=100_000)
    assert api.compras == []


def test_perdida_maxima(archivos):
    agenda = bot.Schedule()
    api = Api(posiciones={"SPY": (10, -999), "QQQ": (10, -1001), "TSLA": (5, -9000)})
    args = (api, Portfolio(api), RiskManager(), universo(), agenda)
    bot.enforce_stops(*args, market_open=False, now=AHORA)
    assert api.cierres == []
    bot.enforce_stops(*args, market_open=True, now=AHORA)
    assert api.cierres == ["QQQ"] and archivos[0]["direction"] == "EXIT_STOP"
    assert not agenda.may_enter("QQQ", AHORA)
    assert agenda.may_enter("QQQ", AHORA + timedelta(days=1)) and agenda.may_enter("SPY", AHORA)


def test_recuerda_el_maximo_al_reiniciar(tmp_path):
    f = tmp_path / "d.csv"
    assert bot.load_peak_equity(f) is None
    f.write_text("date,equity,daily_pnl,cumulative_pnl\n2026-10-24,104325.85,0,0\n2026-12-26,99458.22,0,0\n")
    assert bot.load_peak_equity(f) == 104325.85


@pytest.mark.parametrize("url", ["https://api.alpaca.markets", "https://api.alpaca.markets/paper-api.alpaca.markets"])
def test_se_niega_a_usar_dinero_real(monkeypatch, url):
    for k, v in (("ALPACA_API_KEY", "a"), ("ALPACA_SECRET_KEY", "b"), ("ALPACA_BASE_URL", url)):
        monkeypatch.setenv(k, v)
    with pytest.raises(RuntimeError, match="simulada"):
        bot.create_alpaca_client()
    monkeypatch.setenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets/v2")
    bot.create_alpaca_client()


def test_la_comparacion_llena_en_la_apertura_siguiente():
    df = velas([*[100 + (i % 2) for i in range(160)], 80, 85, 101, 101], 60)
    c = universo()["SPY"] | {"crypto": True, "minutes": 60}
    r = simular(df, "SPY", c, True, 150)
    # compra a 85 (la apertura tras la caída a 80), nunca a 80
    assert r["ops"] == 1 and 0 < r["total"] < 20_000 / 80 * (101 / 85 - 1) * 85


def test_bitcoin_se_puede_comprar_y_vender():
    # El bot original pedía /positions/BTC/USD, recibía 404 y nunca pudo operarlo.
    sube = velas([*RUIDO, 120], 60)
    sube.iloc[-1, sube.columns.get_loc("volume")] = 500
    api = Api(sube)
    procesar(api, symbol="BTC/USD", abierta=False)
    assert [c["symbol"] for c in api.compras] == ["BTCUSD"]
    baja = velas([*RUIDO, 80], 60)
    baja.iloc[-1, baja.columns.get_loc("volume")] = 500
    api = Api(baja, {"BTCUSD": (0.2, -10)})
    procesar(api, symbol="BTC/USD", abierta=False)
    assert api.cierres == ["BTCUSD"]


def test_elegir_activos():
    assert list(bot.select_symbols(universo(), bot.DEFAULT_SYMBOLS)) == ["SPY", "QQQ", "GLD", "USO"]
    assert list(bot.select_symbols(universo(), "qqq, spy")) == ["QQQ", "SPY"]
    for malo in ("SPY,TSLA", " , "):
        with pytest.raises(RuntimeError, match="TRADER_ACTIVOS"):
            bot.select_symbols(universo(), malo)

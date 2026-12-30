import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bot"))
pytest.importorskip("alpaca_trade_api")
import estudio as e  # noqa: E402
import main as bot  # noqa: E402
from repetir import CuentaDeMentira, repetir, universo  # noqa: E402

AZAR = np.random.default_rng(3)


def precios(n, minutos, vol, semilla):
    azar = np.random.default_rng(semilla)
    idx = pd.date_range("2026-03-02", periods=n, freq=f"{minutos}min", tz="UTC")
    c = 100 * np.exp(np.cumsum(azar.standard_t(3, n) * vol))
    df = pd.DataFrame({"open": np.r_[100, c[:-1]], "close": c}, index=idx)
    df["high"] = df.max(axis=1) * (1 + azar.random(n) * vol)
    df["low"] = df[["open", "close"]].min(axis=1) * (1 - azar.random(n) * vol)
    df["volume"] = azar.lognormal(5, 1, n)
    return df


@pytest.mark.parametrize("symbol", ["SPY", "GLD", "USO", "BTC/USD"])
def test_las_senales_son_las_del_bot(symbol):
    c = universo()[symbol]
    df = precios(700, c["minutes"], 0.01, 1)
    comprar, vender = e.senales(df, e.FAMILIA[symbol], e.ACTUALES[symbol])
    for i in range(bot.BAR_LOOKBACK, len(df)):
        v = df.iloc[i - bot.BAR_LOOKBACK + 1:i + 1]
        assert (c["strategy"].decide(v, symbol, False) == "LONG") == comprar[i], i
        assert (c["strategy"].decide(v, symbol, True) == "EXIT_LONG") == vender[i], i


@pytest.mark.parametrize(("symbol", "minimo"), [("SPY", 10), ("USO", 3), ("BTC/USD", 3)])
def test_coincide_con_el_codigo_que_corre_en_vivo(symbol, minimo, monkeypatch):
    monkeypatch.setattr(bot, "append_trade_log", lambda **_: None)
    c = universo()[symbol]
    q = precios(96 * 150, 15, 0.001, 5)
    # IEX no publica velas cuando nadie negocia: suelen faltar antes de la apertura.
    hueco = np.random.default_rng(1).random(len(q)) < 0.4
    if not c["crypto"]:  # bitcoin se negocia sin pausa
        q = q[~(hueco & ((q.index.hour < 13) | ((q.index.hour == 13) & (q.index.minute < 30))))]
    v = (q if c["minutes"] == 15 else q.resample(f"{c['minutes']}min").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna())
    api = CuentaDeMentira({(symbol, str(c["timeframe"])): v}, {symbol: q, "SPY": q},
                          100_000.0, 0.0005, 0.0025)
    desde = pd.Timestamp("2026-04-15", tz="UTC")
    curva = repetir(api, {symbol: c}, desde, q.index[-1])
    sesion = e.en_sesion(q, c["crypto"])
    mia, ops = e.simular(v, c["minutes"], c["max_age_minutes"], sesion[sesion.index >= desde],
                         *e.senales(v, e.FAMILIA[symbol], e.ACTUALES[symbol]),
                         0.0025 if c["crypto"] else 0.0005)
    assert len(ops) == len(api.operaciones) >= minimo
    assert [o["resultado"] for o in ops if "venta" in o] == pytest.approx(
        [o["resultado"] for o in api.operaciones if "venta" in o], rel=0.01, abs=1)


def test_alfa_distingue_habilidad_de_suerte_del_mercado():
    x = AZAR.normal(0.0005, 0.01, 1500)
    solo_mercado = e.alfa(0.2 * x, x)
    assert abs(solo_mercado["a"]) < 1e-12 and solo_mercado["b"] == pytest.approx(0.2)
    con_alfa = e.alfa(0.2 * x + 0.0005 + AZAR.normal(0, 0.002, 1500), x)
    assert con_alfa["p"] < 0.001 and con_alfa["a"] == pytest.approx(0.0005, abs=2e-4)


def test_el_p_no_exagera_con_ruido_dependiente():
    falsos = 0
    for _ in range(400):
        ruido = AZAR.normal(size=802)
        r = ruido[2:] + 0.4 * ruido[1:-1] + 0.2 * ruido[:-2]  # autocorrelado, media cero
        falsos += e.alfa(r, AZAR.normal(size=800))["p"] < 0.05
    assert falsos / 400 < 0.09


def test_holm():
    assert e.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == pytest.approx({"a": 0.03, "c": 0.06, "b": 0.06})


def test_intervalo_cubre_el_valor_real(monkeypatch):
    monkeypatch.setattr(e, "REPETICIONES", 300)
    dentro = 0
    for k in range(60):
        x = AZAR.normal(0, 0.01, 500)
        a, b = e.intervalo(0.3 * x + 0.0002 + AZAR.normal(0, 0.003, 500), x, k)
        dentro += a < 0.0002 < b
    assert dentro >= 51


def test_sobreajuste():
    ruido = AZAR.normal(0, 0.01, (1000, 12))
    assert 0.25 < np.mean([e.pbo(AZAR.normal(0, 0.01, (600, 12)), 10) for _ in range(12)]) < 0.75
    bueno = ruido.copy()
    bueno[:, 3] += 0.003
    assert e.pbo(bueno, 10) < 0.05


def test_dsr_castiga_haber_probado_mucho():
    r = AZAR.normal(0.0006, 0.01, 1500)
    pocos, muchos = list(AZAR.normal(0, 0.02, 3)), list(AZAR.normal(0, 0.04, 200))
    assert e.dsr(r, muchos) < e.dsr(r, pocos)
    # La mejor de 100 series sin ventaja no debe parecer buena.
    R = [AZAR.normal(0, 0.01, 1000) for _ in range(100)]
    s = [e.sharpe(v) for v in R]
    assert e.dsr(R[int(np.argmax(s))], s) < 0.95

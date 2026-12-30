"""Repite el pasado con el bot corregido: ¿qué habría hecho desde una fecha?

    python bot/repetir.py --desde 2026-08-12

Usa el mismo código que corre en vivo (process_symbol, enforce_stops…), pero
contra una cuenta de mentira. No envía órdenes: de Alpaca solo lee precios.

Diferencias con la realidad:
- Revisa cada 15 minutos. En vivo, la pérdida máxima se revisa cada minuto.
- Llena al precio de apertura de ese momento, menos un costo: 0,05 % en
  acciones y 0,25 % en bitcoin.
"""

from __future__ import annotations

import argparse
import logging
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import pandas as pd
import requests
from alpaca_trade_api.rest import APIError, TimeFrame, TimeFrameUnit

import main as bot
from portfolio import Portfolio
from risk_manager import RiskManager
from strategies import MeanReversionStrategy, MomentumBreakoutStrategy, TrendFollowingStrategy

CUARTO = pd.Timedelta(minutes=15)


class CuentaDeMentira:
    """Imita lo que el bot usa de Alpaca, en la hora simulada ``ahora``."""

    def __init__(self, velas: dict, cuartos: dict, capital: float, costo: float,
                 costo_cripto: float) -> None:
        self.velas, self.cuartos = velas, cuartos  # {(símbolo, marco): df}, {símbolo: df}
        self.efectivo, self.costo, self.costo_cripto = capital, costo, costo_cripto
        self.posiciones: dict[str, list[float]] = {}  # símbolo -> [cantidad, precio de entrada]
        self.operaciones: list[dict] = []
        self.ahora: pd.Timestamp | None = None

    @staticmethod
    def _sin_barra(symbol: str) -> None:
        if "/" in symbol:  # igual que Alpaca: la barra rompe la dirección
            raise requests.HTTPError("404 Client Error: Not Found for url")

    @staticmethod
    def _s(symbol: str) -> str:
        return "BTC/USD" if symbol in ("BTCUSD", "BTC-USD") else symbol

    def precio(self, symbol: str) -> float:
        """Apertura del cuarto de hora en curso o, si no hubo, el último cierre."""
        df = self.cuartos[symbol]
        i = df.index.searchsorted(self.ahora, side="right") - 1
        fila = df.iloc[i]
        return float(fila["open"] if df.index[i] + CUARTO > self.ahora else fila["close"])

    def capital(self) -> float:
        return self.efectivo + sum(q * self.precio(s) for s, (q, _) in self.posiciones.items())

    def abierta(self) -> bool:
        ny = self.ahora.tz_convert("America/New_York")
        if not 570 <= ny.hour * 60 + ny.minute < 960:
            return False
        df = self.cuartos["SPY"]  # si SPY no tiene vela, es festivo o cierre anticipado
        return self.ahora.floor("15min") in df.index

    # --- lo que llama el bot
    def get_clock(self): return NS(is_open=self.abierta())
    def get_account(self): return NS(equity=str(self.capital()))
    def list_orders(self, **_): return []

    def _barras(self, symbol, marco):
        df = self.velas[self._s(symbol), str(marco)]
        fin = df.index.searchsorted(self.ahora, side="right")
        return NS(df=df.iloc[max(0, fin - 400):fin])

    def get_bars(self, symbol, marco, **_): return self._barras(symbol, marco)
    def get_crypto_bars(self, symbol, marco, **_): return self._barras(symbol, marco)

    def _posicion(self, s):
        q, entrada = self.posiciones[s]
        p = self.precio(s)
        return NS(symbol=s.replace("/", ""), qty=q, market_value=q * p, avg_entry_price=entrada,
                  current_price=p, unrealized_pl=(p - entrada) * q)

    def list_positions(self): return [self._posicion(s) for s in self.posiciones]

    def get_position(self, symbol):
        self._sin_barra(symbol)
        if self._s(symbol) not in self.posiciones:
            raise APIError({"message": "position does not exist", "code": 40410000})
        return self._posicion(self._s(symbol))

    def _costo(self, s): return self.costo_cripto if s == "BTC/USD" else self.costo

    def submit_order(self, symbol, qty, side, **_):
        s, q = self._s(symbol), float(qty)
        if side != "buy" or s in self.posiciones:
            raise AssertionError("El bot corregido solo compra, y sin tener ya el activo.")
        p = self.precio(s) * (1 + self._costo(s))
        self.efectivo -= q * p
        self.posiciones[s] = [q, p]
        self.operaciones.append({"activo": s, "compra": self.ahora, "cantidad": q, "a": p})
        return NS(filled_avg_price=p)

    def close_position(self, symbol):
        self._sin_barra(symbol)
        s = self._s(symbol)
        q, entrada = self.posiciones.pop(s)
        p = self.precio(s) * (1 - self._costo(s))
        self.efectivo += q * p
        op = next(o for o in reversed(self.operaciones) if o["activo"] == s)
        op |= {"venta": self.ahora, "b": p, "resultado": (p - entrada) * q}


def repetir(api: CuentaDeMentira, universo: dict, desde: pd.Timestamp, hasta: pd.Timestamp,
            con_limite: bool = True) -> pd.Series:
    """Devuelve el capital en cada cuarto de hora."""
    portafolio, riesgo, agenda = Portfolio(api), RiskManager(), bot.Schedule()
    curva = {}
    for t in pd.date_range(desde.ceil("15min"), hasta, freq="15min"):
        api.ahora = t + pd.Timedelta(seconds=61)
        ahora, abierta = api.ahora.to_pydatetime(), api.abierta()
        if con_limite:
            bot.enforce_stops(api, portafolio, riesgo, universo, agenda,
                              market_open=abierta, now=ahora)
        for s, config in universo.items():
            bot.process_symbol(api, portafolio, riesgo, s, config, agenda,
                               market_open=abierta, now=ahora)
        curva[t] = portafolio.get_equity()
    return pd.Series(curva)


def universo() -> dict:
    return bot.build_universe(MeanReversionStrategy(), MomentumBreakoutStrategy(),
                              TrendFollowingStrategy(20, 100), TrendFollowingStrategy(9, 50))


def descargar(api, symbol, marco, crypto, inicio, fin) -> pd.DataFrame:
    partes = []
    while inicio < fin:  # por tramos, porque Alpaca limita las filas por consulta
        hasta = min(inicio + timedelta(days=60), fin)
        partes.append(bot.fetch_ohlcv(api, symbol, marco, crypto=crypto, limit=None,
                                      start=f"{inicio:%Y-%m-%dT%H:%M:%SZ}",
                                      end=f"{hasta:%Y-%m-%dT%H:%M:%SZ}"))
        inicio = hasta
    df = pd.concat(partes)
    return df[~df.index.duplicated()].sort_index()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--desde", default="2026-08-12")
    a = p.parse_args()
    logging.disable(logging.CRITICAL)
    bot.append_trade_log = lambda **_: None  # no toca el historial real

    real, uni = bot.create_alpaca_client(), universo()
    desde, hasta = pd.Timestamp(a.desde, tz="UTC"), pd.Timestamp(datetime.now(timezone.utc))
    inicio, fin = (desde - pd.Timedelta(days=180)).to_pydatetime(), hasta.to_pydatetime()
    cuarto = TimeFrame(15, TimeFrameUnit.Minute)
    velas, cuartos = {}, {}
    for s, c in uni.items():
        velas[s, str(c["timeframe"])] = descargar(real, s, c["timeframe"], c["crypto"], inicio, fin)
        cuartos[s] = (velas[s, str(cuarto)] if (s, str(cuarto)) in velas
                      else descargar(real, s, cuarto, c["crypto"], inicio, fin))

    normales = bot.DEFAULT_SYMBOLS
    for nombre, activos, limite, costo, cripto in (
        ("corregido", normales, True, 0.0005, 0.0025),
        ("sin limite de perdida", normales, False, 0.0005, 0.0025),
        ("sin costos", normales, True, 0.0, 0.0),
        ("solo SPY y QQQ", "SPY,QQQ", True, 0.0005, 0.0025),
        ("con BTC", ",".join(uni), True, 0.0005, 0.0025),
    ):
        api = CuentaDeMentira(velas, cuartos, 100_000.0, costo, cripto)
        curva = repetir(api, bot.select_symbols(uni, activos), desde, hasta, limite)
        cerradas = [o for o in api.operaciones if "venta" in o]
        ganan = [o for o in cerradas if o["resultado"] > 0]
        print(f"\n== {nombre}: capital {curva.iloc[-1]:.0f} ({curva.iloc[-1] - 100_000:+.0f}), "
              f"peor caida {100 * (curva / curva.cummax() - 1).min():.1f}%, "
              f"{len(cerradas)} cerradas, {len(ganan)} ganan, {len(api.posiciones)} abiertas")
        for s in uni:
            r = [o["resultado"] for o in cerradas if o["activo"] == s]
            if r:
                print(f"   {s:<8}{len(r):>3} ops {sum(r):>+8.0f}")
        if nombre == "corregido":
            for o in cerradas:
                print(f"   {o['activo']:<8}{o['compra']:%m-%d %H:%M} {o['a']:>9.2f}  "
                      f"{o['venta']:%m-%d %H:%M} {o['b']:>9.2f} {o['resultado']:>+8.0f}")


if __name__ == "__main__":
    main()

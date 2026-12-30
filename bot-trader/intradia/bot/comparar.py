"""Compara el bot anterior con el corregido sobre los mismos precios.

    python bot/comparar.py --dias 365

Reglas para no engañarse:
- La señal usa velas ya cerradas y la orden se llena en la apertura siguiente,
  dentro del horario de la bolsa.
- Cada compra y cada venta pierde 0,05 %.
- Se separan dos periodos: los parámetros se eligieron con precios anteriores al
  12 de agosto de 2026, así que solo lo posterior es una prueba honesta.
- "Mantener" invierte la misma parte del capital (20 %) y no vuelve a operar.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone

import pandas as pd

from main import BAR_LOOKBACK, build_universe, create_alpaca_client, fetch_ohlcv
from risk_manager import RiskManager
from strategies import MeanReversionStrategy, MomentumBreakoutStrategy, TrendFollowingStrategy

CAPITAL, COSTO = 100_000.0, 0.0005
CORTE = pd.Timestamp("2026-08-12", tz="UTC")


def en_horario(momentos: pd.DatetimeIndex, crypto: bool) -> pd.Series:
    """True si la bolsa está abierta en ese momento (sin contar festivos)."""
    if crypto:
        return pd.Series(True, index=momentos)
    ny = momentos.tz_convert("America/New_York")
    minuto = ny.hour * 60 + ny.minute
    return pd.Series((minuto >= 570) & (minuto < 960), index=momentos)


def simular(df: pd.DataFrame, symbol: str, config: dict, corregido: bool, desde: int) -> dict:
    estrategia, riesgo, crypto = config["strategy"], RiskManager(), config["crypto"]
    fin = df.index + pd.Timedelta(minutes=config["minutes"])
    decide = en_horario(fin, crypto).to_numpy()
    # Las velas de 4 horas cruzan la apertura: se acepta cualquiera del día.
    llena = (en_horario(df.index, crypto).to_numpy() if config["minutes"] < 240
             else [True] * len(df))
    efectivo, cantidad, entrada = CAPITAL, 0.0, 0.0
    pendiente, vetado = None, None
    curva, resultados = [], []
    for i in range(desde, len(df)):
        fila = df.iloc[i]
        if pendiente and llena[i]:
            if pendiente == "LONG":
                precio = fila["open"] * (1 + COSTO)
                cantidad = tamano
                entrada, efectivo = precio, efectivo - cantidad * precio
            else:
                precio = fila["open"] * (1 - COSTO)
                resultados.append((precio - entrada) * cantidad)
                efectivo, cantidad = efectivo + cantidad * precio, 0.0
            pendiente = None
        capital = efectivo + cantidad * fila["close"]
        curva.append(capital)
        if pendiente:
            continue
        ventana = df.iloc[max(0, i - BAR_LOOKBACK + 1): i + 1]
        dia = fin[i].date()
        if corregido:
            if cantidad and (fila["close"] - entrada) * cantidad <= -riesgo.RISK_FRACTION * capital:
                senal, vetado = "EXIT_STOP", dia
            elif config["minutes"] < 240 and not decide[i]:
                continue
            else:
                senal = estrategia.decide(ventana, symbol, cantidad > 0)
                if senal == "LONG" and vetado == dia:
                    senal = "HOLD"
        else:
            senal = estrategia.generate_signals(ventana, symbol)
        if senal == "LONG" and not cantidad:
            tamano = riesgo.calculate_position_size(
                capital, riesgo.calculate_atr(ventana), fila["close"])
            pendiente = "LONG" if tamano > 0 else None
        elif senal.startswith("EXIT") and cantidad:
            pendiente = "EXIT"
    if cantidad:
        resultados.append((df["close"].iloc[-1] * (1 - COSTO) - entrada) * cantidad)
    c = pd.Series(curva)
    ganan = [r for r in resultados if r > 0]
    pierden = [r for r in resultados if r <= 0]
    return {
        "ops": len(resultados), "gana%": 100 * len(ganan) / max(len(resultados), 1),
        "prom+": sum(ganan) / max(len(ganan), 1), "prom-": sum(pierden) / max(len(pierden), 1),
        "total": sum(resultados), "caida%": 100 * (c / c.cummax() - 1).min(),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dias", type=int, default=365)
    dias = p.parse_args().dias
    api = create_alpaca_client()
    universo = build_universe(MeanReversionStrategy(), MomentumBreakoutStrategy(),
                              TrendFollowingStrategy(20, 100), TrendFollowingStrategy(9, 50))
    ahora = datetime.now(timezone.utc)
    print(f"{'':<9}{'periodo':<9}{'version':<11}{'ops':>4}{'gana%':>7}{'prom+':>8}{'prom-':>8}"
          f"{'total':>9}{'caida%':>8}")
    sumas: dict[tuple[str, str], float] = {}
    for symbol, config in universo.items():
        partes, inicio = [], ahora - timedelta(days=dias)
        while inicio < ahora:  # por tramos, porque Alpaca limita las filas por consulta
            hasta = min(inicio + timedelta(days=60), ahora)
            partes.append(fetch_ohlcv(api, symbol, config["timeframe"], crypto=config["crypto"],
                                      limit=None, start=f"{inicio:%Y-%m-%dT%H:%M:%SZ}",
                                      end=f"{hasta:%Y-%m-%dT%H:%M:%SZ}"))
            inicio = hasta
        df = pd.concat(partes)
        df = df[~df.index.duplicated()].sort_index()
        corte = int(df.index.searchsorted(CORTE))
        for periodo, tramo, desde in (("antes", df.iloc[:corte], BAR_LOOKBACK),
                                      ("despues", df.iloc[max(0, corte - BAR_LOOKBACK):], BAR_LOOKBACK)):
            if len(tramo) <= desde + 1:
                continue
            hold = 0.2 * CAPITAL * (tramo["close"].iloc[-1] / tramo["open"].iloc[desde] - 1)
            for version, corregido in (("anterior", False), ("corregido", True)):
                r = simular(tramo, symbol, config, corregido, desde)
                sumas[periodo, version] = sumas.get((periodo, version), 0) + r["total"]
                print(f"{symbol:<9}{periodo:<9}{version:<11}{r['ops']:>4}{r['gana%']:>7.0f}"
                      f"{r['prom+']:>8.0f}{r['prom-']:>8.0f}{r['total']:>9.0f}{r['caida%']:>8.1f}",
                      flush=True)
            sumas[periodo, "mantener"] = sumas.get((periodo, "mantener"), 0) + hold
            print(f"{symbol:<9}{periodo:<9}{'mantener':<11}{'':>27}{hold:>9.0f}", flush=True)
    for (periodo, version), total in sumas.items():
        print(f"{'TOTAL':<9}{periodo:<9}{version:<11}{'':>27}{total:>9.0f}")


if __name__ == "__main__":
    main()

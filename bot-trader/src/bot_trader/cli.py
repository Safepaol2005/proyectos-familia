from __future__ import annotations

import argparse
import json
import sys

from bot_trader.backtest import probar
from bot_trader.bot import correr
from bot_trader.datos import escribir_csv, inventar, leer_csv
from bot_trader.estrategia import ESTRATEGIAS, ComprarYMantener
from bot_trader.riesgo import Limites


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bot-trader")
    sub = p.add_subparsers(dest="orden", required=True)

    b = sub.add_parser("backtest", help="prueba una estrategia con precios del pasado")
    b.add_argument("--csv", help="columnas fecha,apertura,cierre; sin esto usa datos inventados")
    b.add_argument("--estrategia", choices=ESTRATEGIAS, default="cruce")
    b.add_argument("--costo", type=float, default=0.0005)

    d = sub.add_parser("descargar", help="guarda precios diarios de Alpaca en un CSV")
    d.add_argument("simbolo")
    d.add_argument("--dias", type=int, default=1000)

    c = sub.add_parser("correr", help="una pasada del bot en la cuenta simulada")
    c.add_argument("simbolo")
    c.add_argument("--estrategia", choices=ESTRATEGIAS, default="cruce")
    c.add_argument("--enviar", action="store_true",
                   help="envía la orden a la cuenta simulada; sin esto solo la muestra")
    c.add_argument("--diario", default="data/diario.jsonl")

    a = p.parse_args(argv)
    try:
        if a.orden == "backtest":
            _backtest(a)
        else:
            from bot_trader.broker import AlpacaPaper

            broker, simbolo = AlpacaPaper(), a.simbolo.upper()
            if a.orden == "descargar":
                ruta, barras = f"data/{simbolo}.csv", broker.barras(simbolo, a.dias)
                escribir_csv(ruta, barras)
                print(f"{len(barras)} días guardados en {ruta}")
            else:
                r = correr(broker, simbolo, ESTRATEGIAS[a.estrategia](), Limites(),
                           a.diario, a.enviar)
                print(json.dumps(r, ensure_ascii=False, indent=2))
    except ImportError:
        print("Falta la librería de Alpaca: pip install -e '.[alpaca]'", file=sys.stderr)
        return 1
    except Exception as e:  # incluye los rechazos de Alpaca, que tienen su propio tipo
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


def _backtest(a: argparse.Namespace) -> None:
    barras = leer_csv(a.csv) if a.csv else inventar()
    if not a.csv:
        print("Datos inventados: el resultado no dice nada sobre el mercado real.\n")
    elegida = ESTRATEGIAS[a.estrategia]()
    inicio = elegida.minimo - 1
    print(f"{'':<14}{'retorno':>10}{'caída máx.':>12}{'sharpe':>8}{'operaciones':>13}")
    for nombre, e in ((a.estrategia, elegida), ("referencia", ComprarYMantener())):
        r = probar(barras, e, costo=a.costo, inicio=inicio)
        print(f"{nombre:<14}{r.retorno:>10.1%}{r.caida_maxima:>12.1%}"
              f"{r.sharpe:>8.2f}{r.operaciones:>13}")

from __future__ import annotations

import argparse
import sys
from datetime import date

from placas.formato import normalizar, tipo
from placas.revision import PORTALES, Datos, en_regla, revisar


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="placas")
    sub = p.add_subparsers(dest="orden", required=True)
    f = sub.add_parser("leer", help="lee la placa de una foto")
    f.add_argument("foto")
    f.add_argument("--recorte", action="store_true", help="la foto muestra solo la placa")
    r = sub.add_parser("revisar", help="evalúa los datos que viste en los portales")
    r.add_argument("placa")
    r.add_argument("--soat", type=date.fromisoformat, metavar="AAAA-MM-DD")
    r.add_argument("--rtm", type=date.fromisoformat, metavar="AAAA-MM-DD")
    r.add_argument("--rtm-no-aplica", action="store_true")
    r.add_argument("--multas", type=int, metavar="N")
    a = p.parse_args(argv)
    try:
        return _leer(a) if a.orden == "leer" else _revisar(a)
    except (ValueError, OSError) as e:
        print(e, file=sys.stderr)
        return 1


def _leer(a: argparse.Namespace) -> int:
    import cv2

    from placas.lector import LectorPlacas, abrir

    foto, lector = abrir(a.foto), LectorPlacas()
    leida = (lector.leer_recorte(cv2.cvtColor(foto, cv2.COLOR_BGR2GRAY)) if a.recorte
             else lector.leer(foto))
    print(f"Placa: {leida.placa} ({tipo(leida.placa)}), confianza {leida.confianza:.0%}")
    if leida.dudosos:
        print("Revisa:", ", ".join(f"'{leida.placa[i]}' en la posición {i + 1}"
                                   for i in leida.dudosos))
    print("Confirma que la placa sea correcta y consulta en los sitios oficiales:")
    for nombre, url in PORTALES.items():
        print(f"  {nombre}\n    {url}")
    return 0


def _revisar(a: argparse.Namespace) -> int:
    placa = normalizar(a.placa)
    puntos = revisar(Datos(a.soat, a.rtm, a.rtm_no_aplica, a.multas), date.today())
    for x in puntos:
        print(f"{x.nombre:<18}{x.estado:<12}{x.detalle}")
    veredicto = {True: "al día según los datos ingresados", False: "NO está en regla",
                 None: "faltan datos para saberlo"}[en_regla(puntos)]
    print(f"\n{placa}: {veredicto}")
    return 0

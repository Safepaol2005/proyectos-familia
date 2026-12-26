"""Uso desde la terminal. Sirve para probar el núcleo mientras se decide la interfaz."""

from __future__ import annotations

import argparse
import csv
import os
import sys
from dataclasses import replace
from datetime import date

from finanzas.interprete import NoEntendi, interpretar
from finanzas.modelo import Movimiento, Tipo, pesos
from finanzas.repositorio import MovimientoNoExiste, RepositorioSQLite
from finanzas.resumen import limites_de_la_semana, limites_del_mes, resumir


def _mes(texto: str) -> tuple[int, int]:
    try:
        d = date.fromisoformat(f"{texto}-01")
    except ValueError:
        raise argparse.ArgumentTypeError("Usa el formato AAAA-MM, por ejemplo 2026-12.")
    return d.year, d.month


def _parser() -> argparse.ArgumentParser:
    hoy = date.today()
    p = argparse.ArgumentParser(prog="finanzas", description="Gastos e ingresos en COP")
    p.add_argument("--bd", default=os.environ.get("FINANZAS_BD", "data/finanzas.db"),
                   help="archivo de la base de datos")
    sub = p.add_subparsers(dest="orden", required=True)

    a = sub.add_parser("agregar", help="ej: agregar 'gasté 25.000 en almuerzo'")
    a.add_argument("frase")
    a.add_argument("--persona", default="")

    c = sub.add_parser("corregir", help="cambia solo los campos que indiques")
    c.add_argument("id", type=int)
    c.add_argument("--fecha", type=date.fromisoformat)
    c.add_argument("--tipo", type=Tipo, choices=list(Tipo))
    c.add_argument("--valor", type=int)
    c.add_argument("--categoria")
    c.add_argument("--nota")
    c.add_argument("--persona")

    b = sub.add_parser("borrar")
    b.add_argument("id", type=int)

    for nombre, ayuda in (("listar", "movimientos del mes"), ("resumen", "totales del mes"),
                          ("exportar", "movimientos del mes en CSV")):
        s = sub.add_parser(nombre, help=ayuda)
        s.add_argument("mes", nargs="?", type=_mes, default=(hoy.year, hoy.month),
                       metavar="AAAA-MM")
        s.add_argument("--semana", type=date.fromisoformat, metavar="AAAA-MM-DD",
                       help="la semana de lunes a domingo que contiene ese día")
    return p


def _linea(m: Movimiento) -> str:
    persona = f" [{m.persona}]" if m.persona else ""
    return f"#{m.id} {m.fecha} {m.categoria:<12} {pesos(m.con_signo):>14}{persona}  {m.nota}"


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    repo = RepositorioSQLite(args.bd)
    try:
        return _ejecutar(args, repo)
    except (NoEntendi, MovimientoNoExiste, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    finally:
        repo.cerrar()


def _ejecutar(args: argparse.Namespace, repo: RepositorioSQLite) -> int:
    if args.orden == "agregar":
        print(_linea(repo.agregar(interpretar(args.frase, date.today(), args.persona))))
    elif args.orden == "corregir":
        campos = ("fecha", "tipo", "valor", "categoria", "nota", "persona")
        cambios = {k: getattr(args, k) for k in campos if getattr(args, k) is not None}
        print(_linea(repo.corregir(replace(repo.obtener(args.id), **cambios))))
    elif args.orden == "borrar":
        repo.borrar(args.id)
        print(f"Movimiento {args.id} borrado.")
    else:
        limites = (limites_de_la_semana(args.semana) if args.semana
                   else limites_del_mes(*args.mes))
        movimientos = repo.entre(*limites)
        if args.orden == "listar":
            print("\n".join(map(_linea, movimientos)) or "No hay movimientos en esas fechas.")
        elif args.orden == "exportar":
            w = csv.writer(sys.stdout)
            w.writerow(["id", "fecha", "tipo", "valor", "categoria", "nota", "persona"])
            for m in movimientos:
                w.writerow([m.id, m.fecha, m.tipo.value, m.valor, _celda(m.categoria),
                            _celda(m.nota), _celda(m.persona)])
        else:
            r = resumir(movimientos)
            print(f"Ingresos {pesos(r.ingresos):>14}")
            print(f"Gastos   {pesos(r.gastos):>14}")
            print(f"Balance  {pesos(r.balance):>14}")
            for categoria, total in r.gastos_por_categoria.items():
                print(f"  {categoria:<14}{pesos(total):>14}  {total / r.gastos:>4.0%}")
    return 0


def _celda(texto: str) -> str:
    """Evita que Excel ejecute como fórmula un texto que empieza por =, +, - o @."""
    return f"'{texto}" if texto.startswith(("=", "+", "-", "@")) else texto

"""Totales por mes o por semana."""

from __future__ import annotations

import calendar
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta

from finanzas.modelo import Movimiento, Tipo


@dataclass
class Resumen:
    ingresos: int = 0
    gastos: int = 0
    gastos_por_categoria: dict[str, int] = field(default_factory=dict)
    ingresos_por_categoria: dict[str, int] = field(default_factory=dict)

    @property
    def balance(self) -> int:
        return self.ingresos - self.gastos


def limites_del_mes(anio: int, mes: int) -> tuple[date, date]:
    return date(anio, mes, 1), date(anio, mes, calendar.monthrange(anio, mes)[1])


def limites_de_la_semana(dia: date) -> tuple[date, date]:
    """De lunes a domingo."""
    lunes = dia - timedelta(days=dia.weekday())
    return lunes, lunes + timedelta(days=6)


def resumir(movimientos: Iterable[Movimiento]) -> Resumen:
    por_tipo: dict[Tipo, defaultdict[str, int]] = {t: defaultdict(int) for t in Tipo}
    for m in movimientos:
        por_tipo[m.tipo][m.categoria] += m.valor

    def ordenar(d: dict[str, int]) -> dict[str, int]:
        return dict(sorted(d.items(), key=lambda kv: (-kv[1], kv[0])))

    return Resumen(
        ingresos=sum(por_tipo[Tipo.INGRESO].values()),
        gastos=sum(por_tipo[Tipo.GASTO].values()),
        gastos_por_categoria=ordenar(por_tipo[Tipo.GASTO]),
        ingresos_por_categoria=ordenar(por_tipo[Tipo.INGRESO]),
    )

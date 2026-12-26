"""Reglas del negocio. No sabe nada de bases de datos ni de pantallas."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class Tipo(StrEnum):
    GASTO = "gasto"
    INGRESO = "ingreso"


@dataclass(frozen=True, slots=True)
class Movimiento:
    """Un gasto o ingreso.

    `valor` va en pesos enteros y siempre es positivo: el signo lo da `tipo`.
    Se usa int y no float para que las sumas sean exactas.
    """

    fecha: date
    tipo: Tipo
    valor: int
    categoria: str
    nota: str = ""
    persona: str = ""
    id: int | None = None

    def __post_init__(self) -> None:
        if isinstance(self.valor, bool) or not isinstance(self.valor, int):
            raise ValueError("El valor debe ser un número entero de pesos.")
        if self.valor <= 0:
            raise ValueError("El valor debe ser mayor que cero.")
        if not self.categoria.strip():
            raise ValueError("Falta la categoría.")

    @property
    def con_signo(self) -> int:
        return self.valor if self.tipo is Tipo.INGRESO else -self.valor


def pesos(valor: int) -> str:
    """12500 -> '$12.500'"""
    signo = "-" if valor < 0 else ""
    return f"{signo}${abs(valor):,}".replace(",", ".")

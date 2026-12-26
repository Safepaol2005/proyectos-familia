"""Límites que ninguna estrategia puede saltarse."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Limites:
    max_posicion: float = 0.20       # parte máxima del capital en un activo
    max_perdida_diaria: float = 0.02  # si se pierde más hoy, no se compra más
    banda: float = 0.02              # ignora ajustes menores a esta parte del capital

    def __post_init__(self) -> None:
        if not (0 < self.max_posicion <= 1 and 0 < self.max_perdida_diaria < 1
                and 0 <= self.banda < 1):
            raise ValueError("Límites de riesgo inválidos.")


@dataclass(frozen=True)
class Decision:
    cantidad: int  # positiva compra, negativa vende, 0 no hace nada
    motivo: str


def decidir(
    objetivo: float, precio: float, capital: float, capital_ayer: float,
    acciones: float, limites: Limites,
) -> Decision:
    if not all(math.isfinite(x) for x in (objetivo, precio, capital, capital_ayer, acciones)):
        raise ValueError("Llegó un dato que no es un número.")
    if precio <= 0 or capital <= 0 or capital_ayer <= 0:
        raise ValueError("Precio y capital deben ser mayores que cero.")
    if acciones < 0:
        raise ValueError("Hay una posición en corto y el bot no las maneja.")

    limitado = min(max(objetivo, 0.0), limites.max_posicion)
    if limitado == 0:
        n = math.floor(acciones)
        return Decision(-n, "salir del activo") if n else Decision(0, "sin posición")

    cantidad = math.trunc(limitado * capital / precio - acciones)
    if cantidad == 0 or abs(cantidad) * precio < limites.banda * capital:
        return Decision(0, "la posición ya está cerca del objetivo")
    if cantidad > 0 and capital / capital_ayer - 1 <= -limites.max_perdida_diaria:
        return Decision(0, "compra bloqueada por pérdida diaria máxima")
    return Decision(cantidad, f"llevar la posición a {limitado:.0%} del capital")

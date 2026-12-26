"""Prueba una estrategia con precios del pasado.

Dos reglas evitan resultados falsamente buenos:
- Se decide con el cierre de un día y se compra o vende en la apertura del
  siguiente. Nunca se usa un precio que aún no se conocía.
- Cada operación paga un costo.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from bot_trader.datos import Barra, validar
from bot_trader.estrategia import Estrategia


@dataclass(frozen=True)
class Resultado:
    fechas: list[date]
    capital: list[float]
    operaciones: int

    @property
    def retorno(self) -> float:
        return self.capital[-1] / self.capital[0] - 1

    @property
    def caida_maxima(self) -> float:
        """La peor pérdida desde un punto alto. -0.2 significa que cayó 20 %."""
        pico, peor = self.capital[0], 0.0
        for c in self.capital:
            pico = max(pico, c)
            peor = min(peor, c / pico - 1)
        return peor

    @property
    def sharpe(self) -> float:
        """Retorno por unidad de riesgo, anualizado, con tasa libre de riesgo 0."""
        r = [b / a - 1 for a, b in zip(self.capital, self.capital[1:])]
        if len(r) < 2:
            return 0.0
        media = sum(r) / len(r)
        desviacion = math.sqrt(sum((x - media) ** 2 for x in r) / (len(r) - 1))
        return media / desviacion * math.sqrt(252) if desviacion > 1e-12 else 0.0


def probar(
    barras: list[Barra],
    estrategia: Estrategia,
    capital: float = 10_000.0,
    costo: float = 0.0005,
    inicio: int | None = None,
) -> Resultado:
    """`costo` es la fracción perdida por operación (0.0005 = 0,05 %).

    `inicio` es el índice del primer día de decisión. Para comparar dos
    estrategias, usa el mismo en ambas.
    """
    validar(barras)
    inicio = estrategia.minimo - 1 if inicio is None else inicio
    if inicio < estrategia.minimo - 1 or inicio >= len(barras) - 1:
        raise ValueError(
            f"Hay {len(barras)} días y la estrategia necesita más de {estrategia.minimo}."
        )
    cierres = [b.cierre for b in barras]
    efectivo, acciones, anterior, operaciones = capital, 0.0, 0.0, 0
    fechas, curva = [barras[inicio].fecha], [capital]

    for i in range(inicio, len(barras) - 1):
        objetivo = estrategia.objetivo(cierres[: i + 1])
        if not 0 <= objetivo <= 1:
            raise ValueError(f"La estrategia pidió {objetivo}; debe estar entre 0 y 1.")
        siguiente = barras[i + 1]
        if objetivo != anterior:
            precio = siguiente.apertura
            deseadas = objetivo * (efectivo + acciones * precio) / precio
            if deseadas > acciones:  # reserva el costo para no gastar de más
                deseadas = min(deseadas, acciones + efectivo / (precio * (1 + costo)))
            cambio = deseadas - acciones
            efectivo -= cambio * precio + abs(cambio) * precio * costo
            acciones, anterior = deseadas, objetivo
            operaciones += 1
        fechas.append(siguiente.fecha)
        curva.append(efectivo + acciones * siguiente.cierre)
    return Resultado(fechas, curva, operaciones)

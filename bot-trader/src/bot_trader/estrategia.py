"""Estrategias. Cada una responde una sola pregunta: ¿qué parte del capital
debería estar invertida mañana, viendo los cierres hasta hoy?

Para crear otra, escribe una clase con `minimo` y `objetivo` y agrégala a
ESTRATEGIAS. El backtest y el bot la usan sin más cambios.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


class Estrategia(Protocol):
    @property
    def minimo(self) -> int:
        """Cuántos cierres necesita para poder decidir."""

    def objetivo(self, cierres: Sequence[float]) -> float:
        """Fracción del capital a invertir, entre 0 (nada) y 1 (todo)."""


@dataclass(frozen=True)
class ComprarYMantener:
    """La referencia a vencer."""

    minimo: int = 1

    def objetivo(self, cierres: Sequence[float]) -> float:
        return 1.0


@dataclass(frozen=True)
class CruceDeMedias:
    """Invierte cuando el promedio corto está por encima del largo.

    Es un ejemplo para probar el motor, no una recomendación.
    """

    corta: int = 20
    larga: int = 100

    def __post_init__(self) -> None:
        if not 0 < self.corta < self.larga:
            raise ValueError("La media corta debe ser mayor que 0 y menor que la larga.")

    @property
    def minimo(self) -> int:
        return self.larga

    def objetivo(self, cierres: Sequence[float]) -> float:
        corta = sum(cierres[-self.corta:]) / self.corta
        larga = sum(cierres[-self.larga:]) / self.larga
        return 1.0 if corta > larga else 0.0


ESTRATEGIAS = {"cruce": CruceDeMedias, "mantener": ComprarYMantener}

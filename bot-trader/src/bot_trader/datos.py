"""Precios diarios: lectura desde CSV y generación de datos inventados."""

from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Barra:
    """Resumen de un día de mercado."""

    fecha: date
    apertura: float
    cierre: float


def validar(barras: list[Barra]) -> list[Barra]:
    for b in barras:
        if not all(math.isfinite(p) and p > 0 for p in (b.apertura, b.cierre)):
            raise ValueError(f"Precio inválido el {b.fecha}.")
    for a, b in zip(barras, barras[1:]):
        if b.fecha <= a.fecha:
            raise ValueError(f"Fechas repetidas o en desorden cerca del {b.fecha}.")
    return barras


def leer_csv(ruta: str | Path) -> list[Barra]:
    """Espera las columnas fecha, apertura y cierre."""
    with open(ruta, newline="", encoding="utf-8") as f:
        return validar([
            Barra(date.fromisoformat(x["fecha"]), float(x["apertura"]), float(x["cierre"]))
            for x in csv.DictReader(f)
        ])


def escribir_csv(ruta: str | Path, barras: list[Barra]) -> None:
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "apertura", "cierre"])
        w.writerows((b.fecha, b.apertura, b.cierre) for b in barras)


def inventar(dias: int = 1000, semilla: int = 7) -> list[Barra]:
    """Precios al azar. Sirven para probar el código, no para juzgar una estrategia."""
    azar = random.Random(semilla)
    fecha, cierre, barras = date(2020, 1, 1), 100.0, []
    while len(barras) < dias:
        fecha += timedelta(days=1)
        if fecha.weekday() >= 5:
            continue
        apertura = cierre * math.exp(azar.gauss(0, 0.003))
        cierre = apertura * math.exp(azar.gauss(0.0003, 0.011))
        barras.append(Barra(fecha, round(apertura, 4), round(cierre, 4)))
    return barras

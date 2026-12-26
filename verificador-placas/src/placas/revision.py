"""Dice si los documentos están al día con los datos que la persona consultó.

No consulta portales. La persona entra al sitio oficial, hace la consulta y
escribe aquí lo que vio.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

PORTALES = {
    "RUNT (SOAT, revisión técnico-mecánica y datos del vehículo)":
        "https://www.runt.gov.co/actores/ciudadano/consulta-de-vehiculos-por-placa",
    "SIMIT (multas y comparendos)": "https://www.fcm.org.co/simit/",
}


@dataclass(frozen=True)
class Datos:
    """None significa que no se sabe, no que esté bien."""

    soat_vence: date | None = None
    rtm_vence: date | None = None
    rtm_no_aplica: bool = False  # vehículo que aún no debe hacer su primera revisión
    multas_pendientes: int | None = None


@dataclass(frozen=True)
class Punto:
    nombre: str
    estado: str  # "al día", "por vencer", "problema" o "sin dato"
    detalle: str


def _vencimiento(nombre: str, vence: date | None, hoy: date, aviso: int) -> Punto:
    if vence is None:
        return Punto(nombre, "sin dato", "falta consultarlo")
    dias = (vence - hoy).days
    if dias < 0:
        return Punto(nombre, "problema", f"venció el {vence}")
    if dias <= aviso:
        return Punto(nombre, "por vencer", f"vence el {vence}, en {dias} días")
    return Punto(nombre, "al día", f"vence el {vence}")


def revisar(d: Datos, hoy: date, aviso: int = 30) -> list[Punto]:
    if d.multas_pendientes is None:
        multas = Punto("Multas", "sin dato", "falta consultarlo")
    elif d.multas_pendientes:
        multas = Punto("Multas", "problema", f"{d.multas_pendientes} pendientes")
    else:
        multas = Punto("Multas", "al día", "sin pendientes")
    rtm = (Punto("Técnico-mecánica", "al día", "aún no le aplica") if d.rtm_no_aplica
           else _vencimiento("Técnico-mecánica", d.rtm_vence, hoy, aviso))
    return [_vencimiento("SOAT", d.soat_vence, hoy, aviso), rtm, multas]


def en_regla(puntos: list[Punto]) -> bool | None:
    """True, False, o None si falta algún dato para saberlo."""
    estados = {p.estado for p in puntos}
    if "problema" in estados:
        return False
    return None if "sin dato" in estados else True

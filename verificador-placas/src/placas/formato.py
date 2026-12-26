"""Qué es una placa válida. ABC123 en carros y ABC12D en motos."""

from __future__ import annotations

import re

ANCHO, ALTO = 144, 72  # tamaño de la imagen que recibe el modelo

LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITOS = "0123456789"
FINAL = DIGITOS + LETRAS

# Qué caracteres admite cada una de las seis posiciones.
POSICIONES = (LETRAS, LETRAS, LETRAS, DIGITOS, DIGITOS, FINAL)

_PLACA = re.compile(r"[A-Z]{3}\d{2}[A-Z\d]")


def normalizar(texto: str) -> str:
    """'abc-123' -> 'ABC123'. Lanza ValueError si no tiene forma de placa."""
    placa = re.sub(r"[\s\-·.]", "", texto).upper()
    if not _PLACA.fullmatch(placa):
        raise ValueError(f"'{texto}' no tiene forma de placa: ABC123 o ABC12D.")
    return placa


def tipo(placa: str) -> str:
    return "carro" if placa[-1] in DIGITOS else "moto"

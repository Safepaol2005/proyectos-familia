"""Convierte una frase en un movimiento: 'gasté 25 mil en almuerzo ayer'.

Funciona con reglas, sin IA y sin costo. Si no entiende, lanza NoEntendi en
vez de adivinar: un registro equivocado es peor que volver a preguntar.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date, timedelta

from finanzas.modelo import Movimiento, Tipo


class NoEntendi(ValueError):
    pass


_INGRESO = {
    "recibi", "ingreso", "ingresaron", "gane", "cobre", "consignaron", "sueldo",
    "salario", "nomina", "vendi", "pagaron",
}
_GASTO = {
    "gaste", "gasto", "pague", "compre", "costo", "pago", "compra", "mercado",
    "almuerzo", "arriendo", "taxi", "transferi",
}

# Se revisa en orden: gana la primera categoría que tenga una palabra de la frase.
CATEGORIAS: dict[Tipo, dict[str, set[str]]] = {
    Tipo.GASTO: {
        "mercado": {"mercado", "supermercado", "d1", "ara", "exito", "plaza"},
        "comida": {"almuerzo", "desayuno", "cena", "comida", "restaurante", "tinto",
                   "cafe", "domicilio"},
        "transporte": {"taxi", "bus", "transmilenio", "gasolina", "peaje",
                       "parqueadero", "uber", "pasaje", "pasajes"},
        "vivienda": {"arriendo", "administracion", "hipoteca"},
        "servicios": {"luz", "agua", "gas", "internet", "celular", "energia"},
        "salud": {"medicina", "medicinas", "drogueria", "medico", "odontologo", "eps"},
        "educacion": {"matricula", "colegio", "universidad", "curso", "libros"},
    },
    Tipo.INGRESO: {
        "salario": {"sueldo", "salario", "nomina", "quincena"},
        "ventas": {"vendi", "venta"},
        "honorarios": {"honorarios", "contrato"},
    },
}

_MULTIPLO = {"mil": 1_000, "k": 1_000, "millon": 1_000_000, "millones": 1_000_000}
_VALOR = re.compile(
    r"(?<![\w.,])\$?\s?(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d{1,2})?)"
    r"\s?(millones|millon|mil|k)?(?![\w]|[.,]\d)"
)
_FECHA = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def leer_valor(numero: str, multiplo: str | None = None) -> int:
    """En Colombia '25.000' son veinticinco mil; '1.5 millones', un millón y medio."""
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", numero):
        base, decimales = re.sub(r"[.,]", "", numero), ""
    else:
        base, _, decimales = numero.replace(",", ".").partition(".")
    if decimales and not multiplo:
        raise NoEntendi(f"No es claro cuánto es '{numero}'. Escríbelo sin decimales.")
    factor = _MULTIPLO.get(multiplo or "", 1)
    total = int(base) * factor
    if decimales:
        total += int(decimales) * factor // 10 ** len(decimales)
    return total


def interpretar(frase: str, hoy: date, persona: str = "") -> Movimiento:
    texto = _normalizar(frase)

    fecha = hoy
    if m := _FECHA.search(texto):
        try:
            fecha = date(*map(int, m.groups()))
        except ValueError:
            raise NoEntendi(f"La fecha {m.group()} no existe.") from None
        texto = texto.replace(m.group(), " ")
    elif re.search(r"\b(anteayer|antier)\b", texto):
        fecha = hoy - timedelta(days=2)
    elif re.search(r"\bayer\b", texto):
        fecha = hoy - timedelta(days=1)

    valores = _VALOR.findall(texto)
    if not valores:
        raise NoEntendi("No encontré el valor. Ejemplo: 'gasté 25.000 en almuerzo'.")
    if len(valores) > 1:
        raise NoEntendi("Encontré varios valores. Registra un movimiento a la vez.")
    valor = leer_valor(valores[0][0], valores[0][1] or None)

    palabras = set(re.findall(r"[a-z0-9]+", texto))
    es_ingreso, es_gasto = bool(palabras & _INGRESO), bool(palabras & _GASTO)
    if es_ingreso == es_gasto:
        raise NoEntendi("No sé si es gasto o ingreso. Empieza con 'gasté' o 'recibí'.")
    tipo = Tipo.INGRESO if es_ingreso else Tipo.GASTO

    categoria = next(
        (c for c, claves in CATEGORIAS[tipo].items() if palabras & claves), "otros"
    )
    return Movimiento(fecha, tipo, valor, categoria, frase.strip(), persona)

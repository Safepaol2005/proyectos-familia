"""Una pasada del bot: mira, decide, anota y, si se le pide, envía la orden."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from bot_trader.broker import Broker
from bot_trader.estrategia import Estrategia
from bot_trader.riesgo import Limites, decidir


def correr(
    broker: Broker, simbolo: str, estrategia: Estrategia, limites: Limites,
    diario: str | Path, enviar: bool = False,
) -> dict:
    registro: dict = {
        "hora": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "simbolo": simbolo, "estrategia": repr(estrategia), "cantidad": 0,
        "enviada": False,
    }
    try:
        _decidir_y_enviar(registro, broker, simbolo, estrategia, limites, enviar)
    except Exception as e:
        registro["motivo"] = f"error: {e}"
        raise
    finally:
        _anotar(diario, registro)
    return registro


def _decidir_y_enviar(registro, broker, simbolo, estrategia, limites, enviar) -> None:
    if not broker.mercado_abierto():
        registro["motivo"] = "mercado cerrado"
        return
    if broker.ordenes_pendientes(simbolo):
        registro["motivo"] = "ya hay una orden pendiente"
        return
    cierres = [b.cierre for b in broker.barras(simbolo, estrategia.minimo)]
    if len(cierres) < estrategia.minimo:
        registro["motivo"] = f"faltan datos: {len(cierres)} de {estrategia.minimo} días"
        return

    cuenta, objetivo = broker.cuenta(), estrategia.objetivo(cierres)
    d = decidir(objetivo, cierres[-1], cuenta.capital, cuenta.capital_ayer,
                broker.acciones(simbolo), limites)
    registro |= {"objetivo": objetivo, "precio": cierres[-1], "capital": cuenta.capital,
                 "cantidad": d.cantidad, "motivo": d.motivo}
    if d.cantidad and enviar:
        # Alpaca rechaza un id repetido: correr el bot dos veces el mismo día no
        # duplica la orden.
        lado = "compra" if d.cantidad > 0 else "venta"
        id_orden = f"familia-{simbolo}-{broker.hoy()}-{lado}"
        registro["orden"] = broker.enviar(simbolo, d.cantidad, id_orden)
        registro["enviada"] = True


def _anotar(ruta: str | Path, registro: dict) -> None:
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")

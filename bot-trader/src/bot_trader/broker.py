"""Conexión con Alpaca, siempre en la cuenta simulada."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Protocol
from zoneinfo import ZoneInfo

from bot_trader.datos import Barra, validar

NUEVA_YORK = ZoneInfo("America/New_York")


@dataclass(frozen=True)
class Cuenta:
    capital: float
    capital_ayer: float


class Broker(Protocol):
    def hoy(self) -> date: ...
    def mercado_abierto(self) -> bool: ...
    def cuenta(self) -> Cuenta: ...
    def acciones(self, simbolo: str) -> float: ...
    def ordenes_pendientes(self, simbolo: str) -> int: ...
    def barras(self, simbolo: str, dias: int) -> list[Barra]: ...
    def enviar(self, simbolo: str, cantidad: int, id_orden: str) -> str: ...


class AlpacaPaper:
    """`paper=True` está fijo a propósito: no hay opción para usar dinero real."""

    def __init__(self, clave: str | None = None, secreto: str | None = None) -> None:
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.trading.client import TradingClient

        clave = clave or os.environ.get("ALPACA_API_KEY")
        secreto = secreto or os.environ.get("ALPACA_SECRET_KEY")
        if not clave or not secreto:
            raise RuntimeError("Faltan ALPACA_API_KEY y ALPACA_SECRET_KEY en el entorno.")
        self._trading = TradingClient(clave, secreto, paper=True)
        self._datos = StockHistoricalDataClient(clave, secreto)

    def hoy(self) -> date:
        return self._trading.get_clock().timestamp.date()

    def mercado_abierto(self) -> bool:
        return bool(self._trading.get_clock().is_open)

    def cuenta(self) -> Cuenta:
        c = self._trading.get_account()
        return Cuenta(float(c.equity), float(c.last_equity))

    def acciones(self, simbolo: str) -> float:
        return sum(float(p.qty) for p in self._trading.get_all_positions()
                   if p.symbol == simbolo)

    def ordenes_pendientes(self, simbolo: str) -> int:
        from alpaca.trading.enums import QueryOrderStatus
        from alpaca.trading.requests import GetOrdersRequest

        filtro = GetOrdersRequest(status=QueryOrderStatus.OPEN, symbols=[simbolo])
        return len(self._trading.get_orders(filtro))

    def barras(self, simbolo: str, dias: int) -> list[Barra]:
        """Los últimos `dias` días completos. Excluye hoy, que puede estar a medias."""
        from alpaca.data.enums import Adjustment, DataFeed
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame

        hoy = self.hoy()
        pedido = StockBarsRequest(
            symbol_or_symbols=simbolo, timeframe=TimeFrame.Day,
            start=_medianoche(hoy - timedelta(days=dias * 2 + 10)), end=_medianoche(hoy),
            feed=DataFeed.IEX, adjustment=Adjustment.ALL,
        )
        crudas = self._datos.get_stock_bars(pedido).data.get(simbolo, [])
        barras = [
            Barra(b.timestamp.astimezone(NUEVA_YORK).date(), float(b.open), float(b.close))
            for b in crudas
        ]
        return validar([b for b in barras if b.fecha < hoy])[-dias:]

    def enviar(self, simbolo: str, cantidad: int, id_orden: str) -> str:
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest

        orden = self._trading.submit_order(MarketOrderRequest(
            symbol=simbolo, qty=abs(cantidad),
            side=OrderSide.BUY if cantidad > 0 else OrderSide.SELL,
            time_in_force=TimeInForce.DAY, client_order_id=id_orden,
        ))
        return str(orden.id)


def _medianoche(d: date) -> datetime:
    return datetime(d.year, d.month, d.day, tzinfo=NUEVA_YORK)

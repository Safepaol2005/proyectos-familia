import json
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as NS

import pytest

from bot_trader.bot import correr
from bot_trader.broker import Cuenta
from bot_trader.datos import Barra
from bot_trader.estrategia import ComprarYMantener, CruceDeMedias
from bot_trader.riesgo import Limites, decidir

L = Limites(max_posicion=0.2, max_perdida_diaria=0.02, banda=0.02)


@pytest.mark.parametrize(
    ("objetivo", "capital_ayer", "acciones", "esperado"),
    [
        (1.0, 10_000, 0, 20),      # nunca más de 20 % del capital
        (0.0, 10_000, 20, -20),    # salir vende todo
        (1.0, 10_000, 19, 0),      # ajuste demasiado pequeño
        (1.0, 10_500, 0, 0),       # perdió más de 2 % hoy: no compra
        (0.0, 10_500, 20, -20),    # pero sí puede vender
        (1.0, 10_000, 30, -10),    # posición pasada del límite: reduce
        (0.0, 10_000, 0, 0),
    ],
)
def test_limites(objetivo, capital_ayer, acciones, esperado):
    assert decidir(objetivo, 100, 10_000, capital_ayer, acciones, L).cantidad == esperado


def test_rechaza_datos_absurdos():
    for args in ((float("nan"), 100, 1, 1, 0), (1, 0, 1, 1, 0), (1, 100, 1, 1, -5)):
        with pytest.raises(ValueError):
            decidir(*args, L)


class BrokerFalso:
    def __init__(self, **k):
        self.abierto, self.pendientes, self.enviadas = True, 0, []
        self.__dict__.update(k)

    def hoy(self): return date(2026, 1, 5)
    def mercado_abierto(self): return self.abierto
    def cuenta(self): return Cuenta(10_000, 10_000)
    def acciones(self, s): return 0
    def ordenes_pendientes(self, s): return self.pendientes
    def barras(self, s, dias): return [Barra(date(2026, 1, 2), 100, 100)]

    def enviar(self, s, n, id_orden):
        self.enviadas.append((s, n, id_orden))
        return "abc"


def test_sin_enviar_solo_anota(tmp_path):
    b, diario = BrokerFalso(), tmp_path / "d.jsonl"
    r = correr(b, "SPY", ComprarYMantener(), L, diario)
    assert r["cantidad"] == 20 and not r["enviada"] and b.enviadas == []
    assert json.loads(diario.read_text())["motivo"]


def test_envia_con_id_del_dia(tmp_path):
    b = BrokerFalso()
    correr(b, "SPY", ComprarYMantener(), L, tmp_path / "d", enviar=True)
    assert b.enviadas == [("SPY", 20, "familia-SPY-2026-01-05-compra")]


@pytest.mark.parametrize("cambio", [{"abierto": False}, {"pendientes": 1}])
def test_no_opera_cuando_no_debe(tmp_path, cambio):
    b = BrokerFalso(**cambio)
    correr(b, "SPY", ComprarYMantener(), L, tmp_path / "d", enviar=True)
    assert b.enviadas == []


def test_no_opera_sin_datos_suficientes(tmp_path):
    b = BrokerFalso()
    r = correr(b, "SPY", CruceDeMedias(), L, tmp_path / "d", enviar=True)
    assert "faltan datos" in r["motivo"] and b.enviadas == []


def test_un_error_queda_en_el_diario(tmp_path):
    b = BrokerFalso()
    b.enviar = lambda *a: (_ for _ in ()).throw(RuntimeError("rechazada"))
    with pytest.raises(RuntimeError):
        correr(b, "SPY", ComprarYMantener(), L, tmp_path / "d", enviar=True)
    assert "rechazada" in (tmp_path / "d").read_text()


def test_adaptador_de_alpaca():
    pytest.importorskip("alpaca")
    from bot_trader.broker import AlpacaPaper

    a = AlpacaPaper("clave", "secreto")
    assert "paper-api" in a._trading._base_url.value

    pedidos = []
    ahora = datetime(2026, 1, 6, 15, tzinfo=timezone.utc)
    a._trading = NS(
        get_clock=lambda: NS(timestamp=ahora, is_open=True),
        get_all_positions=lambda: [NS(symbol="SPY", qty="3"), NS(symbol="QQQ", qty="9")],
        get_orders=lambda f: [1],
        submit_order=lambda o: pedidos.append(o) or NS(id="x"),
    )
    dias = [datetime(2026, 1, 4, 5, tzinfo=timezone.utc) + timedelta(days=i) for i in range(3)]
    a._datos = NS(get_stock_bars=lambda p: NS(
        data={"SPY": [NS(timestamp=t, open=1, close=2) for t in dias]}))

    assert a.acciones("SPY") == 3
    assert a.ordenes_pendientes("SPY") == 1
    assert [b.fecha.day for b in a.barras("SPY", 5)] == [4, 5]  # excluye hoy
    a.enviar("SPY", -3, "id-1")
    assert (pedidos[0].qty, pedidos[0].side.value) == (3, "sell")

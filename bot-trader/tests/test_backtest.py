from datetime import date, timedelta

import pytest

from bot_trader.backtest import Resultado, probar
from bot_trader.cli import main
from bot_trader.datos import Barra, escribir_csv, inventar, leer_csv
from bot_trader.estrategia import ComprarYMantener, CruceDeMedias


def barras(*precios):
    """Cada precio es (apertura, cierre)."""
    return [Barra(date(2026, 1, 1) + timedelta(days=i), a, c)
            for i, (a, c) in enumerate(precios)]


def test_compra_en_la_apertura_siguiente():
    # Decide con el cierre 100 y compra a 200, no a 100.
    r = probar(barras((100, 100), (200, 220)), ComprarYMantener(), capital=1000, costo=0)
    assert r.capital == pytest.approx([1000, 1100])


def test_cobra_el_costo_y_no_usa_mas_efectivo_del_que_hay():
    r = probar(barras((100, 100), (100, 100)), ComprarYMantener(), capital=1010, costo=0.01)
    assert r.capital[-1] == pytest.approx(1000)
    assert r.operaciones == 1


def test_la_estrategia_nunca_ve_el_futuro():
    vistos = []

    class Espia:
        minimo = 1

        def objetivo(self, cierres):
            vistos.append(list(cierres))
            return 0.0

    probar(barras((1, 10), (1, 20), (1, 30)), Espia())
    assert vistos == [[10], [10, 20]]


def test_cambiar_el_futuro_no_cambia_el_pasado():
    a = inventar(300)
    b = a[:250] + [Barra(x.fecha, x.apertura * 3, x.cierre * 3) for x in a[250:]]
    ra, rb = (probar(x, CruceDeMedias(5, 20)) for x in (a, b))
    n = 250 - 19
    assert ra.capital[:n] == rb.capital[:n]


def test_metricas():
    r = Resultado([], [100, 120, 90, 110], 0)
    assert r.retorno == pytest.approx(0.10)
    assert r.caida_maxima == pytest.approx(-0.25)
    assert Resultado([], [100, 100, 100], 0).sharpe == 0


def test_rechaza_datos_malos():
    with pytest.raises(ValueError):
        probar(barras((100, 100), (0, 100)), ComprarYMantener())
    with pytest.raises(ValueError):
        probar(list(reversed(barras((1, 1), (1, 1)))), ComprarYMantener())
    with pytest.raises(ValueError):
        probar(barras((1, 1)), ComprarYMantener())


def test_csv_ida_y_vuelta(tmp_path, capsys):
    ruta = tmp_path / "x.csv"
    escribir_csv(ruta, inventar(200))
    assert leer_csv(ruta) == inventar(200)
    assert main(["backtest", "--csv", str(ruta)]) == 0
    assert "referencia" in capsys.readouterr().out

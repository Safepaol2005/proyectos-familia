from datetime import date

import pytest

from finanzas.cli import main
from finanzas.interprete import NoEntendi, interpretar
from finanzas.modelo import Movimiento, Tipo, pesos
from finanzas.repositorio import MovimientoNoExiste, RepositorioSQLite
from finanzas.resumen import limites_de_la_semana, limites_del_mes, resumir

HOY = date(2026, 3, 1)


@pytest.mark.parametrize(
    ("frase", "tipo", "valor", "categoria", "fecha"),
    [
        ("gasté 25.000 en almuerzo", Tipo.GASTO, 25_000, "comida", HOY),
        ("Pagué $180.000 de luz ayer", Tipo.GASTO, 180_000, "servicios", date(2026, 2, 28)),
        ("compré mercado por 350 mil", Tipo.GASTO, 350_000, "mercado", HOY),
        ("gasté 12k en taxi", Tipo.GASTO, 12_000, "transporte", HOY),
        ("recibí 1.5 millones de honorarios", Tipo.INGRESO, 1_500_000, "honorarios", HOY),
        ("me pagaron 2.300.000 de sueldo", Tipo.INGRESO, 2_300_000, "salario", HOY),
        ("gasté 8000 en un regalo", Tipo.GASTO, 8_000, "otros", HOY),
        ("gasté 40.000 en gasolina 2026-02-15", Tipo.GASTO, 40_000, "transporte",
         date(2026, 2, 15)),
        ("gasté 25.000, en almuerzo.", Tipo.GASTO, 25_000, "comida", HOY),
        ("gasté 1,05 millones en matrícula", Tipo.GASTO, 1_050_000, "educacion", HOY),
        ("anteayer pagué 5.000", Tipo.GASTO, 5_000, "otros", date(2026, 2, 27)),
    ],
)
def test_interpreta_frases(frase, tipo, valor, categoria, fecha):
    m = interpretar(frase, HOY)
    assert (m.tipo, m.valor, m.categoria, m.fecha) == (tipo, valor, categoria, fecha)


@pytest.mark.parametrize(
    "frase",
    [
        "gasté en almuerzo",                  # sin valor
        "25.000 algo",                        # no dice si es gasto o ingreso
        "gasté 5.000 en bus y 9.000 en café",  # dos valores
        "gasté 12.50 en pan",                 # ambiguo en pesos
        "gasté 0 en pan",
        "gasté 5.000 en pan 2026-02-30",
        "",
    ],
)
def test_prefiere_preguntar_a_adivinar(frase):
    with pytest.raises(ValueError):
        interpretar(frase, HOY)


def test_no_acepta_valores_invalidos():
    for valor in (0, -5, 10.5, True):
        with pytest.raises(ValueError):
            Movimiento(HOY, Tipo.GASTO, valor, "comida")


def test_guarda_corrige_y_borra(tmp_path):
    ruta = tmp_path / "f.db"
    repo = RepositorioSQLite(ruta)
    m = repo.agregar(Movimiento(HOY, Tipo.GASTO, 1_000, " Comida "))
    repo.cerrar()

    repo = RepositorioSQLite(ruta)
    assert repo.obtener(m.id).categoria == "comida"
    repo.corregir(Movimiento(HOY, Tipo.GASTO, 2_000, "comida", id=m.id))
    assert repo.obtener(m.id).valor == 2_000
    repo.borrar(m.id)
    with pytest.raises(MovimientoNoExiste):
        repo.borrar(m.id)


def test_resumen_solo_cuenta_el_mes():
    repo = RepositorioSQLite()
    for f, t, v, c in [
        (date(2026, 1, 31), Tipo.GASTO, 999, "comida"),
        (date(2026, 2, 1), Tipo.GASTO, 100, "comida"),
        (date(2026, 2, 28), Tipo.GASTO, 300, "mercado"),
        (date(2026, 2, 10), Tipo.INGRESO, 1_000, "salario"),
        (date(2026, 3, 1), Tipo.GASTO, 999, "comida"),
    ]:
        repo.agregar(Movimiento(f, t, v, c))
    r = resumir(repo.entre(*limites_del_mes(2026, 2)))
    assert (r.ingresos, r.gastos, r.balance) == (1_000, 400, 600)
    assert list(r.gastos_por_categoria) == ["mercado", "comida"]


def test_semana_de_lunes_a_domingo():
    semana = (date(2026, 12, 28), date(2027, 1, 3))
    assert limites_de_la_semana(date(2026, 12, 28)) == semana
    assert limites_de_la_semana(date(2027, 1, 3)) == semana


def test_pesos():
    assert pesos(1_250_000) == "$1.250.000"
    assert pesos(-900) == "-$900"


def test_terminal(tmp_path, capsys):
    bd = ["--bd", str(tmp_path / "x" / "f.db")]
    assert main([*bd, "agregar", "gasté 25.000 en almuerzo", "--persona", "Ana"]) == 0
    assert main([*bd, "corregir", "1", "--valor", "30000"]) == 0
    assert main([*bd, "corregir", "1", "--nota", "=1+1"]) == 0
    capsys.readouterr()
    assert main([*bd, "resumen"]) == 0
    assert "$30.000" in capsys.readouterr().out
    assert main([*bd, "resumen", "--semana", date.today().isoformat()]) == 0
    assert "$30.000" in capsys.readouterr().out
    assert main([*bd, "exportar"]) == 0
    assert "'=1+1" in capsys.readouterr().out
    assert main([*bd, "borrar", "7"]) == 1
    assert main([*bd, "agregar", "hola"]) == 1

"""Las mismas pruebas contra SQLite y Postgres, y luego la API.

Postgres se prueba si existe la variable PRUEBAS_PG con la dirección de una base
VACÍA: las pruebas borran la tabla movimientos.
"""

import os
from datetime import date

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from finanzas import api  # noqa: E402
from finanzas.modelo import Movimiento, Tipo  # noqa: E402
from finanzas.repositorio import MovimientoNoExiste, RepositorioSQLite  # noqa: E402

PG = os.environ.get("PRUEBAS_PG")
necesita_pg = pytest.mark.skipif(not PG, reason="define PRUEBAS_PG")


@pytest.fixture
def pg():
    import psycopg

    from finanzas.repositorio_pg import RepositorioPostgres

    with psycopg.connect(PG) as con:
        con.execute("DROP TABLE IF EXISTS movimientos")
    repo = RepositorioPostgres(PG)
    yield repo
    repo.cerrar()


@pytest.fixture(params=["sqlite", pytest.param("postgres", marks=necesita_pg)])
def repo(request):
    return RepositorioSQLite() if request.param == "sqlite" else request.getfixturevalue("pg")


def test_ambas_bases_se_comportan_igual(repo):
    d = date(2026, 2, 1)
    a = repo.agregar(Movimiento(d, Tipo.GASTO, 3_000_000_000, " Comida ", " x ", "ana"))
    assert (a.categoria, a.nota, a.persona, a.valor) == ("comida", "x", "ana", 3_000_000_000)
    assert repo.obtener(a.id) == a
    b = repo.agregar(Movimiento(date(2026, 1, 31), Tipo.INGRESO, 5, "ventas"))
    assert repo.entre(date(2026, 1, 1), d) == [b, a]
    assert repo.entre(d, d) == [a]
    assert repo.corregir(Movimiento(d, Tipo.GASTO, 7, "bus", id=a.id)).valor == 7
    repo.borrar(a.id)
    for accion in (lambda: repo.obtener(a.id), lambda: repo.borrar(a.id),
                   lambda: repo.corregir(Movimiento(d, Tipo.GASTO, 7, "bus", id=a.id))):
        with pytest.raises(MovimientoNoExiste):
            accion()


@pytest.fixture
def cliente(pg, monkeypatch):
    monkeypatch.setattr(api, "hoy", lambda: date(2026, 12, 25))
    with TestClient(api.crear_app(pg), headers={"X-Usuario": "ana"}) as c:
        yield c


@necesita_pg
def test_api_completa(cliente):
    assert cliente.get("/salud").status_code == 200
    r = cliente.post("/api/frases", json={"frase": "gasté 25.000 en almuerzo"})
    assert r.status_code == 201 and r.json()["persona"] == "ana"
    id_, ruta = r.json()["id"], f"/api/movimientos/{r.json()['id']}"

    datos = {"fecha": "2026-12-24", "tipo": "gasto", "valor": 40_000, "categoria": "Mercado"}
    r = cliente.put(ruta, json=datos, headers={"X-Usuario": "luis"})
    assert r.json() == {**datos, "id": id_, "categoria": "mercado", "nota": "", "persona": "ana"}
    cliente.post("/api/movimientos", json={**datos, "tipo": "ingreso", "valor": 100_000})

    s = cliente.get("/api/resumen").json()
    assert (s["desde"], s["hasta"]) == ("2026-12-21", "2026-12-27")
    assert (s["ingresos"], s["gastos"], s["balance"]) == (100_000, 40_000, 60_000)
    assert len(cliente.get("/api/movimientos?desde=2026-12-01&hasta=2026-12-31").json()) == 2

    assert cliente.delete(ruta).status_code == 204
    assert cliente.delete(ruta).status_code == 404


@necesita_pg
def test_api_rechaza_datos_malos(cliente):
    bien = {"fecha": "2026-12-24", "tipo": "gasto", "valor": 1, "categoria": "x"}
    for cambio in ({"valor": 0}, {"valor": 1.5}, {"tipo": "otro"}, {"categoria": " "},
                   {"fecha": "2026-02-30"}):
        assert cliente.post("/api/movimientos", json={**bien, **cambio}).status_code == 422
    r = cliente.post("/api/frases", json={"frase": "hola"})
    assert r.status_code == 422 and "valor" in r.json()["detail"]
    assert cliente.get("/api/resumen?desde=2026-12-31&hasta=2026-01-01").status_code == 422

"""Guarda los movimientos en Postgres: la base que comparte la familia."""

from __future__ import annotations

from datetime import date

from psycopg_pool import ConnectionPool

from finanzas.modelo import Movimiento, Tipo
from finanzas.repositorio import MovimientoNoExiste

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS movimientos (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha     DATE   NOT NULL,
    tipo      TEXT   NOT NULL CHECK (tipo IN ('gasto', 'ingreso')),
    valor     BIGINT NOT NULL CHECK (valor > 0),
    categoria TEXT   NOT NULL,
    nota      TEXT   NOT NULL DEFAULT '',
    persona   TEXT   NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS ix_movimientos_fecha ON movimientos (fecha);
"""

_CAMPOS = "id, fecha, tipo, valor, categoria, nota, persona"


class RepositorioPostgres:
    def __init__(self, url: str) -> None:
        # Varias personas a la vez: cada petición toma una conexión y la devuelve.
        self._pool = ConnectionPool(url, min_size=1, max_size=5, open=False)
        self._pool.open(wait=True, timeout=30)
        with self._pool.connection() as con:
            con.execute(_ESQUEMA)

    def cerrar(self) -> None:
        self._pool.close()

    def agregar(self, m: Movimiento) -> Movimiento:
        return self._una(
            "INSERT INTO movimientos (fecha, tipo, valor, categoria, nota, persona)"
            f" VALUES (%s, %s, %s, %s, %s, %s) RETURNING {_CAMPOS}", _valores(m), None)

    def obtener(self, id_: int) -> Movimiento:
        return self._una(f"SELECT {_CAMPOS} FROM movimientos WHERE id = %s", (id_,), id_)

    def corregir(self, m: Movimiento) -> Movimiento:
        return self._una(
            "UPDATE movimientos SET fecha=%s, tipo=%s, valor=%s, categoria=%s, nota=%s,"
            f" persona=%s WHERE id=%s RETURNING {_CAMPOS}", (*_valores(m), m.id), m.id)

    def borrar(self, id_: int) -> None:
        self._una(f"DELETE FROM movimientos WHERE id = %s RETURNING {_CAMPOS}", (id_,), id_)

    def entre(self, desde: date, hasta: date) -> list[Movimiento]:
        """Movimientos con desde <= fecha <= hasta, del más viejo al más nuevo."""
        with self._pool.connection() as con:
            filas = con.execute(
                f"SELECT {_CAMPOS} FROM movimientos WHERE fecha BETWEEN %s AND %s"
                " ORDER BY fecha, id", (desde, hasta)).fetchall()
        return [_a_movimiento(f) for f in filas]

    def _una(self, sql: str, valores: tuple, id_: int | None) -> Movimiento:
        with self._pool.connection() as con:
            fila = con.execute(sql, valores).fetchone()
        if fila is None:
            raise MovimientoNoExiste(f"No existe el movimiento {id_}.")
        return _a_movimiento(fila)


def _valores(m: Movimiento) -> tuple:
    return (m.fecha, m.tipo.value, m.valor, m.categoria.strip().lower(), m.nota.strip(),
            m.persona.strip())


def _a_movimiento(f: tuple) -> Movimiento:
    return Movimiento(id=f[0], fecha=f[1], tipo=Tipo(f[2]), valor=f[3], categoria=f[4],
                      nota=f[5], persona=f[6])

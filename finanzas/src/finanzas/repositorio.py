"""Guarda los movimientos en SQLite, para usar la terminal sin instalar nada.

La base compartida es Postgres (ver repositorio_pg.py). Las dos clases tienen
los mismos métodos y pasan las mismas pruebas.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

from finanzas.modelo import Movimiento, Tipo

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS movimientos (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha     TEXT    NOT NULL,
    tipo      TEXT    NOT NULL CHECK (tipo IN ('gasto', 'ingreso')),
    valor     INTEGER NOT NULL CHECK (valor > 0),
    categoria TEXT    NOT NULL,
    nota      TEXT    NOT NULL DEFAULT '',
    persona   TEXT    NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS ix_movimientos_fecha ON movimientos (fecha);
"""

_CAMPOS = "id, fecha, tipo, valor, categoria, nota, persona"


class MovimientoNoExiste(LookupError):
    pass


class RepositorioSQLite:
    def __init__(self, ruta: str | Path = ":memory:") -> None:
        if str(ruta) != ":memory:":
            Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(str(ruta))
        self._con.executescript(_ESQUEMA)

    def cerrar(self) -> None:
        self._con.close()

    def agregar(self, m: Movimiento) -> Movimiento:
        with self._con:
            cur = self._con.execute(
                "INSERT INTO movimientos (fecha, tipo, valor, categoria, nota, persona)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                _valores(m),
            )
        return self.obtener(cur.lastrowid)

    def obtener(self, id_: int) -> Movimiento:
        fila = self._con.execute(
            f"SELECT {_CAMPOS} FROM movimientos WHERE id = ?", (id_,)
        ).fetchone()
        if fila is None:
            raise MovimientoNoExiste(f"No existe el movimiento {id_}.")
        return _a_movimiento(fila)

    def corregir(self, m: Movimiento) -> Movimiento:
        with self._con:
            cur = self._con.execute(
                "UPDATE movimientos SET fecha=?, tipo=?, valor=?, categoria=?, nota=?,"
                " persona=? WHERE id=?",
                (*_valores(m), m.id),
            )
        if cur.rowcount == 0:
            raise MovimientoNoExiste(f"No existe el movimiento {m.id}.")
        return self.obtener(m.id)

    def borrar(self, id_: int) -> None:
        with self._con:
            cur = self._con.execute("DELETE FROM movimientos WHERE id = ?", (id_,))
        if cur.rowcount == 0:
            raise MovimientoNoExiste(f"No existe el movimiento {id_}.")

    def entre(self, desde: date, hasta: date) -> list[Movimiento]:
        """Movimientos con desde <= fecha <= hasta, del más viejo al más nuevo."""
        filas = self._con.execute(
            f"SELECT {_CAMPOS} FROM movimientos WHERE fecha BETWEEN ? AND ?"
            " ORDER BY fecha, id",
            (desde.isoformat(), hasta.isoformat()),
        )
        return [_a_movimiento(f) for f in filas]


def _valores(m: Movimiento) -> tuple:
    return (
        m.fecha.isoformat(), m.tipo.value, m.valor, m.categoria.strip().lower(),
        m.nota.strip(), m.persona.strip(),
    )


def _a_movimiento(f: tuple) -> Movimiento:
    return Movimiento(
        id=f[0], fecha=date.fromisoformat(f[1]), tipo=Tipo(f[2]), valor=f[3],
        categoria=f[4], nota=f[5], persona=f[6],
    )

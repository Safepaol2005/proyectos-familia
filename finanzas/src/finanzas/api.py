"""Servidor web. Une el núcleo con la página que vive en finanzas/web/.

La documentación para probar cada ruta está en /docs.

No tiene inicio de sesión propio: en el servidor, Caddy pide usuario y clave
antes de llegar aquí y avisa quién es en el encabezado X-Usuario. Por eso este
puerto no se debe publicar directamente en internet.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from finanzas.interprete import interpretar
from finanzas.modelo import Movimiento, Tipo
from finanzas.repositorio import MovimientoNoExiste
from finanzas.resumen import limites_de_la_semana, resumir

COLOMBIA = ZoneInfo("America/Bogota")


class Frase(BaseModel):
    frase: str = Field(max_length=300, examples=["gasté 25.000 en almuerzo"])


class Datos(BaseModel):
    fecha: date
    tipo: Tipo
    valor: int = Field(gt=0, le=10**12, strict=True)
    categoria: str = Field(min_length=1, max_length=40)
    nota: str = Field(default="", max_length=300)


class Guardado(Datos):
    id: int
    persona: str


class ResumenPeriodo(BaseModel):
    desde: date
    hasta: date
    ingresos: int
    gastos: int
    balance: int
    gastos_por_categoria: dict[str, int]
    ingresos_por_categoria: dict[str, int]


def hoy() -> date:
    """La fecha en Colombia: el servidor puede estar en otra zona horaria."""
    return datetime.now(COLOMBIA).date()


def quien(x_usuario: Annotated[str, Header(include_in_schema=False)] = "local") -> str:
    return x_usuario


def periodo(desde: date | None = None, hasta: date | None = None) -> tuple[date, date]:
    """Sin fechas, la semana actual de lunes a domingo."""
    lunes, domingo = limites_de_la_semana(desde or hoy())
    desde, hasta = desde or lunes, hasta or domingo
    if desde > hasta:
        raise ValueError("La fecha inicial es posterior a la final.")
    return desde, hasta


Persona = Annotated[str, Depends(quien)]
Periodo = Annotated[tuple[date, date], Depends(periodo)]


def _salida(m: Movimiento) -> Guardado:
    return Guardado(id=m.id, fecha=m.fecha, tipo=m.tipo, valor=m.valor,
                    categoria=m.categoria, nota=m.nota, persona=m.persona)


def crear_app(repo=None, web: Path | None = None) -> FastAPI:
    @asynccontextmanager
    async def vida(app: FastAPI):
        if repo is not None:
            app.state.repo = repo
            yield
            return
        from finanzas.repositorio_pg import RepositorioPostgres

        app.state.repo = RepositorioPostgres(os.environ["DATABASE_URL"])
        yield
        app.state.repo.cerrar()

    app = FastAPI(title="Finanzas de la familia", lifespan=vida)

    @app.exception_handler(MovimientoNoExiste)
    def _no_existe(_: Request, e: MovimientoNoExiste) -> JSONResponse:
        return JSONResponse({"detail": str(e)}, status_code=404)

    @app.exception_handler(ValueError)
    def _dato_malo(_: Request, e: ValueError) -> JSONResponse:
        return JSONResponse({"detail": str(e)}, status_code=422)

    @app.get("/salud")
    def salud(req: Request) -> dict[str, str]:
        req.app.state.repo.entre(hoy(), hoy())  # falla si la base no responde
        return {"estado": "bien"}

    @app.post("/api/frases", status_code=201)
    def agregar_frase(f: Frase, req: Request, persona: Persona) -> Guardado:
        """Registra un movimiento escrito como frase."""
        return _salida(req.app.state.repo.agregar(interpretar(f.frase, hoy(), persona)))

    @app.post("/api/movimientos", status_code=201)
    def agregar(d: Datos, req: Request, persona: Persona) -> Guardado:
        """Registra un movimiento desde un formulario."""
        m = Movimiento(**d.model_dump(), persona=persona)
        return _salida(req.app.state.repo.agregar(m))

    @app.get("/api/movimientos")
    def listar(p: Periodo, req: Request) -> list[Guardado]:
        return [_salida(m) for m in req.app.state.repo.entre(*p)]

    @app.put("/api/movimientos/{id_}")
    def corregir(id_: int, d: Datos, req: Request) -> Guardado:
        """Cambia los datos. Conserva quién lo registró."""
        persona = req.app.state.repo.obtener(id_).persona
        m = Movimiento(**d.model_dump(), persona=persona, id=id_)
        return _salida(req.app.state.repo.corregir(m))

    @app.delete("/api/movimientos/{id_}", status_code=204)
    def borrar(id_: int, req: Request) -> None:
        req.app.state.repo.borrar(id_)

    @app.get("/api/resumen")
    def resumen(p: Periodo, req: Request) -> ResumenPeriodo:
        r = resumir(req.app.state.repo.entre(*p))
        return ResumenPeriodo(
            desde=p[0], hasta=p[1], ingresos=r.ingresos, gastos=r.gastos, balance=r.balance,
            gastos_por_categoria=r.gastos_por_categoria,
            ingresos_por_categoria=r.ingresos_por_categoria)

    web = web or Path(os.environ.get("FINANZAS_WEB", "web"))
    if web.is_dir():
        app.mount("/", StaticFiles(directory=web, html=True), name="web")
    return app


app = crear_app()

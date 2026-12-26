# Asistente de finanzas

Registra gastos e ingresos en pesos a partir de frases normales. El servidor, la base y las pruebas funcionan. Falta la página, que está en [tareas/luis-esteban.md](../tareas/luis-esteban.md).

## El servidor

Desde la raíz del repositorio, `docker compose up --build`. La página queda en http://localhost:8000 y las rutas se prueban en http://localhost:8000/docs.

## Probarlo en la terminal, sin Docker

```bash
cd finanzas
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -e ".[dev,servidor]"
finanzas agregar "gasté 25.000 en almuerzo"
finanzas agregar "recibí 1.5 millones de honorarios"
finanzas resumen                       # el mes actual
finanzas resumen --semana 2026-12-25   # la semana de ese día
finanzas listar
pytest
```

La terminal usa su propio archivo, `finanzas/data/finanzas.db`. No comparte datos con el servidor.

Las pruebas de Postgres se saltan si no defines `PRUEBAS_PG` con la dirección de una base vacía. En cada Pull Request corren siempre.

## Cómo está hecho

| Archivo | Responsabilidad |
|---|---|
| `modelo.py` | Qué es un movimiento y qué valores son válidos |
| `interprete.py` | Convierte una frase en un movimiento |
| `repositorio.py` | Guarda y busca en SQLite, para la terminal |
| `repositorio_pg.py` | Guarda y busca en Postgres, la base compartida |
| `api.py` | Rutas que usa la página |
| `resumen.py` | Totales por mes o semana y por categoría |
| `cli.py` | Comandos de terminal |

El resto del código no conoce la base de datos ni la interfaz. Por eso se pudo pasar a Postgres sin tocar el núcleo.

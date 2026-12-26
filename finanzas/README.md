# Asistente de finanzas

Registra gastos e ingresos en pesos a partir de frases normales. El núcleo funciona y tiene pruebas. Falta la interfaz, que se decide en [TAREAS.md](../TAREAS.md).

## Probarlo

```bash
cd finanzas
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
finanzas agregar "gasté 25.000 en almuerzo"
finanzas agregar "recibí 1.5 millones de honorarios"
finanzas resumen                       # el mes actual
finanzas resumen --semana 2026-12-25   # la semana de ese día
finanzas listar
pytest
```

Los datos quedan en `finanzas/data/finanzas.db`, que Git ignora.

## Cómo está hecho

| Archivo | Responsabilidad |
|---|---|
| `modelo.py` | Qué es un movimiento y qué valores son válidos |
| `interprete.py` | Convierte una frase en un movimiento |
| `repositorio.py` | Guarda y busca en SQLite |
| `resumen.py` | Totales por mes o semana y por categoría |
| `cli.py` | Comandos de terminal |

El resto del código no conoce la base de datos ni la interfaz. Por eso se puede agregar una web o un bot sin tocar el núcleo.

# Bot trader

Prueba estrategias con precios del pasado y opera **solo en la cuenta simulada (paper) de Alpaca**. No hay opción para usar dinero real.

La estrategia incluida es un ejemplo para probar el motor, no una recomendación de inversión.

## Probarlo sin cuenta

```bash
cd bot-trader
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -e ".[dev,alpaca]"
bot-trader backtest
pytest
```

## Con la cuenta simulada

Con Docker, pon las claves en `.env` y usa `docker compose run --rm bot correr SPY` desde la raíz. Sin Docker:

Crea una cuenta *Paper Only* en Alpaca y genera sus claves. Cada persona usa las suyas.

```bash
export ALPACA_API_KEY=...        # en Windows PowerShell: $env:ALPACA_API_KEY="..."
export ALPACA_SECRET_KEY=...
bot-trader descargar SPY         # guarda data/SPY.csv
bot-trader backtest --csv data/SPY.csv
bot-trader correr SPY            # muestra qué haría
bot-trader correr SPY --enviar   # envía la orden a la cuenta simulada
```

## Cómo está hecho

| Archivo | Responsabilidad |
|---|---|
| `datos.py` | Leer, validar e inventar precios |
| `estrategia.py` | Decidir qué parte del capital invertir |
| `riesgo.py` | Límites que ninguna estrategia puede saltarse |
| `backtest.py` | Simular el pasado sin mirar el futuro |
| `broker.py` | Hablar con Alpaca |
| `bot.py` | Unir todo y anotar cada decisión en `data/diario.jsonl` |

## El bot intradía

[`intradia/`](intradia/) es el bot que corre en el servidor desde agosto, corregido. Opera cinco activos durante el día. Los dos se conservan mientras se decide B-1 y B-2.

## Límites actuales

- Maneja un activo a la vez, con datos diarios y sin posiciones en corto.
- El backtest no aplica los límites de `riesgo.py` ni simula falta de liquidez.
- La conexión con Alpaca se probó con respuestas simuladas, no con una cuenta.

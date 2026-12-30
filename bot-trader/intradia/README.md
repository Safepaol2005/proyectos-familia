# Bot intradía

Opera SPY, QQQ, GLD y USO en la **cuenta simulada** de Alpaca. Viene de `sapalacioso/Trader` y corre en el servidor desde agosto de 2026. Esta es la versión corregida.

| Activo | Velas | Idea |
|---|---|---|
| SPY, QQQ | 15 minutos | Compra tras una caída fuerte y vende al volver al promedio |
| BTC (apagado) | 1 hora | Compra si rompe el máximo reciente con mucho volumen |
| GLD, USO | 4 horas | Compra cuando el promedio corto cruza por encima del largo |

## Qué se corrigió

Las ideas y sus parámetros no cambiaron. Cambió cómo se ejecutan.

| Antes | Ahora |
|---|---|
| Imaginaba su posición a partir de los precios. Podía creer que estaba en corto teniendo una compra | Pregunta a la cuenta qué tiene |
| El freno de emergencia (caída de 10 %) también bloqueaba las ventas | Solo bloquea compras |
| Al reiniciar olvidaba el capital máximo, y el freno empezaba de cero | Lo lee de `daily_pnl.csv` |
| Sin pérdida máxima por operación | Cierra si pierde más de 1 % del capital, y no vuelve a comprar ese activo ese día |
| Decidía con la vela a medio formar | Solo con velas cerradas |
| Enviaba órdenes antes de abrir la bolsa | Solo con la bolsa abierta. BTC opera siempre |
| Pedía 180 días de precios cada minuto | Una vez por vela, y solo los días que necesita |
| Intentaba ventas en corto que Alpaca rechaza con fracciones | Solo compras |
| Nunca pudo operar BTC: pedía una dirección que Alpaca no reconoce y fallaba siempre (301 intentos de compra) | La dirección es correcta. BTC queda apagado hasta decidir B-1; se enciende con `TRADER_ACTIVOS` |
| Aceptaba cualquier dirección de Alpaca | Se niega a arrancar si no es la cuenta simulada |

El 1 % sale del límite de riesgo que el bot ya declaraba y no aplicaba. Es un punto de partida: cambiarlo es parte de la decisión B-2.

## ¿Gana dinero?

**No hay evidencia de que gane.** Con cinco años de historia, ninguna de las cinco estrategias tiene una ventaja que no se explique por tener el activo. Ver el [experimento 1](../experimentos/01-resultados.md).

## Medirlo

```bash
docker compose run --rm trader python bot/comparar.py --dias 365
```

Compara la versión anterior, la corregida y comprar y mantener. Mira sobre todo el periodo "despues": los parámetros se eligieron con precios anteriores, así que "antes" siempre se ve mejor de lo que es.

### Resultado del 29 de diciembre de 2026

Ganancia o pérdida en dólares sobre 100.000, con 0,05 % de costo por orden. Cada activo se simuló por separado.

| Activo | Antes del 12 de agosto: anterior / corregido / mantener | Después: anterior / corregido / mantener |
|---|---|---|
| SPY | 979 / 742 / 2.272 | 15 / 41 / −948 |
| QQQ | 3.371 / 1.744 / 3.165 | 275 / −21 / −1.357 |
| BTC | −3.816 / −3.602 / −6.255 | −1.801 / −1.753 / −4.881 |
| GLD | 0 / 0 / −2.955 | 0 / 0 / −3.999 |
| USO | −9 / −9 / 1.587 | −2.702 / −2.881 / 1.020 |
| **Total** | **524 / −1.125 / −2.186** | **−4.213 / −4.613 / −10.164** |

Qué dice y qué no:

- **Las correcciones no hacen ganar más.** Hacen que el bot haga lo que dice y limitan un accidente.
- **Ninguna estrategia muestra una ventaja clara** en el periodo honesto. SPY y QQQ quedan en cero; BTC y USO pierden.
- Perdió menos que mantener porque el mercado cayó y el bot pasa mucho tiempo sin comprar. En un mercado que sube ocurriría lo contrario.
- La simulación del bot anterior no es exacta: el real perdió 542 dólares hasta el 26 de diciembre y nunca operó BTC. Decidía con velas a medio formar, y eso no se puede reproducir con velas cerradas. Lo de BTC era un error, explicado arriba.

### ¿Y si hubiera estado trabajando desde el 12 de agosto?

`bot/repetir.py` corre el código real del bot sobre los precios de cada momento, contra una cuenta de mentira. Resultado hasta el 29 de diciembre de 2026, en dólares sobre 100.000:

| Versión | Resultado | Peor caída |
|---|---|---|
| **Bot anterior, resultado real** | **−788** | −5,1 % |
| Corregido | −2.738 | −5,9 % |
| Corregido, sin pérdida máxima por operación | −2.670 | −5,9 % |
| Corregido, solo SPY y QQQ | +84 | −2,7 % |
| Corregido, con BTC | −5.155 | −10,4 % |

Por activo:

| Activo | Anterior, real | Corregido |
|---|---|---|
| SPY | −619 | +108 |
| QQQ | +181 | −23 |
| USO | −578 | −2.823 |

- **Las correcciones no habrían dado más dinero.** En SPY y QQQ habrían ayudado un poco. USO lo borra, con solo tres operaciones.
- Tres operaciones son muy pocas para juzgar USO. En octubre el bot anterior compró y vendió con horas de diferencia y ganó 541 donde el corregido pierde.
- "Solo SPY y QQQ" se ve mejor porque ya sabemos qué pasó. No es prueba de que vaya a ganar.
- La suma por activo del bot anterior no da −788 porque anotaba precios estimados, no los de la venta.

```bash
docker compose run --rm trader python bot/repetir.py --desde 2026-08-12
```

## Ponerlo en el servidor

Los dos bots no pueden operar la misma cuenta a la vez. Las compras abiertas no se pierden: el nuevo pregunta a la cuenta qué tiene.

1. Pon en `/opt/proyectos-familia/.env` las claves de Alpaca y `N8N_WEBHOOK_URL`.
2. Apaga el anterior y copia su historial:

   ```bash
   cd /root/trader/Trader && docker compose stop
   cd /opt/proyectos-familia
   docker compose --profile trader build
   docker compose run --rm --user root -v /root/trader/Trader:/viejo:ro trader \
     sh -c "cp /viejo/trades.csv /viejo/daily_pnl.csv /data/ && chown app /data/*.csv"
   ```

3. Enciende el nuevo y mira qué hace:

   ```bash
   docker compose --profile trader up -d trader trader-reportes
   docker compose logs -f trader
   ```

**Para volver atrás:** `docker compose stop trader trader-reportes` y, en `/root/trader/Trader`, `docker compose start`.

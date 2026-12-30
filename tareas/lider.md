# Tareas del líder: el bot trader, el servidor y la revisión

## Servidor

- [x] **1. Une el Pull Request #2** para que los demás puedan empezar.
- [ ] **2. Sube el proyecto a DigitalOcean** con [`despliegue/README.md`](../despliegue/README.md).
  *Lista cuando:* las tres personas entran con su usuario desde el celular.
- [ ] **3. Avisa que ya se pueden registrar gastos reales** solo cuando funcionen las copias de seguridad (I-1).

## Bot trader

> **Antes de decidir B-1 y B-2,** lee el [experimento 1](../bot-trader/experimentos/01-resultados.md): ninguna estrategia actual mostró ventaja. Ahí están también las reglas de la prueba en vivo de los dos bots.

> En el servidor corren `trader-bot_engine-1` y `trader-bot_reporter-1`, en la cuenta simulada. Su versión corregida está en [`bot-trader/intradia/`](../bot-trader/intradia/). Dos bots no pueden operar la misma cuenta: para probar otro, crea una cuenta simulada aparte.

- [ ] **4. 🟢 Conecta tu cuenta *Paper Only*.** Pon las claves en `.env`.

  ```bash
  docker compose run --rm bot descargar SPY
  docker compose run --rm bot backtest --csv data/SPY.csv
  docker compose run --rm bot correr SPY
  ```

  *Lista cuando:* el último comando muestra una decisión con el precio real. Sin `--enviar` no manda órdenes.
- [ ] **5. 🟡 Prueba el costo** en 0, 0,05 % y 0,5 % con `--costo`.
  *Lista cuando:* sabes desde qué costo la estrategia deja de tener sentido.
- [ ] **6. 🔴 Decisiones B-1 y B-2** (abajo).
- [ ] **7. 🔴 Programa la estrategia** en `estrategia.py`, con pruebas, y compárala con comprar y mantener.
- [ ] **8. 🟡 Decisión B-3** y deja el bot corriendo en la cuenta simulada.
  *Lista cuando:* lleva 20 días de mercado y cada decisión está en el diario.

## Equipo

- [ ] Revisar cada Pull Request con preguntas antes que con correcciones.
- [ ] Aceptar o devolver las decisiones, sin tomarlas por ellos.
- [ ] Mantener `CLAUDE.md` al día con cada decisión aceptada.

## Decisiones

**B-1. ¿Qué activos y cada cuánto?** El motor maneja un activo con datos diarios.
- Averigua: qué datos entrega gratis Alpaca y qué parte del mercado cubren.
- Cuidado con: operar más seguido. Los costos y los errores crecen con cada operación.

**B-2. ¿Qué idea se prueba?** Escribe primero **por qué** debería funcionar y qué resultado te haría abandonarla. Después mira los datos.
- Averigua: qué es el sobreajuste (*overfitting*) y qué es separar datos para diseñar y para evaluar.
- Cuidado con: probar 50 combinaciones y mostrar la mejor. Di siempre cuántas probaste.

**B-3. ¿Cómo corre todos los días?** Con `cron` en el servidor u otra forma de programarlo.
- Averigua: cómo te enteras de un error y qué pasa si el servidor se reinicia a mitad de la tarea.
- Cuidado con: horarios. La bolsa de Nueva York cambia de hora en el año y Colombia no.

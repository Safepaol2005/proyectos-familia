# Tareas y decisiones

La base técnica ya funciona. Lo que falta depende de decisiones que toman ustedes: cómo se usa, dónde viven los datos, qué estrategia se prueba y cómo se demuestra que sirve.

## Quién hace qué

Hay dos rutas. Cada quien toma una completa, así decide y también construye.

| | Ruta Producto | Ruta Datos |
|---|---|---|
| **Te va si…** | Te fijas en cómo se ve y se usa una app, y te gusta preguntarle a la gente qué necesita | Te gustan los números, los experimentos y buscar por qué algo falla |
| **Proyectos** | Finanzas y pantalla de placas | Bot trader y precisión del lector de placas |
| **Propuesta** | Luis Esteban, que ya empezó a diseñar la página de finanzas | Edicson |

La propuesta se puede cambiar. Para confirmarla, cada quien hace la tarea 1 de **ambas** rutas y se queda con la que le dio más curiosidad, no con la más fácil.

**Nivel:** 🟢 para empezar · 🟡 pide investigar · 🔴 pide probar varias opciones. Si nunca has programado, haz las 🟢 en orden. Si ya programas, haz la tarea 1 y salta a la primera decisión.

**El líder** (cuenta con Claude Pro) hace el código pesado, revisa cada Pull Request y acepta las decisiones. No decide por ustedes: si una propuesta no convence, hace preguntas.

## Cómo se toma una decisión

1. Copia [`docs/decisiones/0000-plantilla.md`](docs/decisiones/0000-plantilla.md) con el código de la decisión, por ejemplo `docs/decisiones/F-1-interfaz.md`.
2. Investiga al menos dos opciones y **prueba con tus manos** la que prefieras, aunque sea en pequeño.
3. Abre un Pull Request solo con ese archivo. Se discute ahí.
4. Cuando se acepte, se construye. Antes no.

---

## Ruta Producto

### Tareas

| # | Nivel | Tarea | Está lista cuando… |
|---|---|---|---|
| 1 | 🟢 | Instala `finanzas`, registra 10 movimientos inventados y anota 5 frases que no entendió o entendió mal | Hay un *issue* en GitHub con cada frase y lo que esperabas |
| 2 | 🟢 | Agrega categorías y palabras en `interprete.py` para que esas frases funcionen | Cada frase es un caso nuevo en `test_finanzas.py` y las pruebas pasan |
| 3 | 🟡 | Pregunta a 3 personas de la familia cómo anotan hoy sus gastos y por qué dejan de hacerlo | Hay un resumen sin nombres ni valores reales |
| 4 | 🟡 | **Decide F-1 y F-2** | Las dos decisiones están aceptadas |
| 5 | 🟡 | Dibuja las pantallas o la conversación: registrar, corregir y ver la semana o el mes | Otra persona registra un gasto con tu dibujo sin que le expliques |
| 6 | 🔴 | Construye la primera versión usando `interpretar()`, `RepositorioSQLite` y `resumir()` | Alguien registra un gasto real desde su celular en menos de 15 segundos |
| 7 | 🔴 | **Decide F-3** y constrúyela | Una prueba demuestra que una persona no ve lo que no debe |
| 8 | 🟡 | **Decide P-3** y diseña la pantalla de placas | El resultado se entiende sin leer instrucciones |

### Decisiones

> **Ya hay una propuesta para F-1 y F-2.** El [Pull Request #1](https://github.com/Safepaol2005/proyectos-familia/pull/1) plantea una página web que guarda los datos en el navegador (`localStorage`) y resume por semana. Falta compararla con otra opción y responder dos preguntas:
>
> 1. Con `localStorage` cada navegador tiene sus propios datos y se pierden si se borran. ¿Cómo verán todos los mismos gastos?
> 2. El núcleo en Python ya valida, guarda y resume. ¿La página lo usa por medio de un servidor o repite esa lógica en JavaScript? ¿Qué se gana y qué se pierde?

**F-1. ¿Por dónde se registra un gasto?** Web, WhatsApp, Telegram u otra.
- Averigua: qué cuesta cada una al mes, qué permisos o verificación pide y si funciona sin internet.
- Cuidado con: elegir la que se ve mejor en vez de la que la gente usará el día 30.

**F-2. ¿Dónde viven los datos?** Hoy es un archivo SQLite en un computador. Puede seguir así, ir a un servidor propio o a una base de datos en la nube.
- Averigua: quién podría leer los datos, cómo se recuperan si se daña el equipo y qué pasa cuando se acaba el plan gratuito.
- Cuidado con: decidir esto antes que F-1. La interfaz limita las opciones.

**F-3. ¿Qué ve cada persona?** Todo compartido, todo privado o una mezcla.
- Averigua: cómo inicia sesión cada quien y qué pasa con un gasto que pagan entre dos.
- Cuidado con: la privacidad dentro de la familia. Pregunta antes de asumir que todos quieren compartir.

**P-3. ¿Qué se le dice a la persona cuando la lectura es dudosa?** El lector entrega la placa, una confianza y los caracteres dudosos.
- Averigua: cómo muestran las dudas otras apps que leen documentos.
- Cuidado con: mostrar "95 %" y que se entienda como "el auto está en regla". Son cosas distintas.

---

## Ruta Datos

### Tareas

| # | Nivel | Tarea | Está lista cuando… |
|---|---|---|---|
| 1 | 🟢 | Instala `bot-trader`, corre `bot-trader backtest` y explica con tus palabras cada columna | La explicación está en un *issue* y otra persona la entiende |
| 2 | 🟢 | Crea tu cuenta *Paper Only* en Alpaca, descarga `SPY` y repite el backtest con datos reales | Compartes la tabla de resultados, sin claves |
| 3 | 🟡 | Prueba el costo en 0, 0,05 % y 0,5 %, y explica qué cambia | Dices desde qué costo la estrategia deja de tener sentido |
| 4 | 🔴 | **Decide B-1 y B-2** | Las dos decisiones están aceptadas |
| 5 | 🔴 | Programa tu estrategia en `estrategia.py` | Tiene pruebas y se compara con comprar y mantener |
| 6 | 🟡 | Reúne 30 fotos de placas propias o de personas que den permiso. No se suben al repositorio | Hay una tabla con el porcentaje de placas leídas bien y los errores más comunes |
| 7 | 🔴 | **Decide P-1** con esos resultados y mejora el lector | El porcentaje sube en fotos que no usaste para mejorar |
| 8 | 🟡 | **Decide B-3** y deja el bot corriendo en la cuenta simulada | Lleva 20 días de mercado y cada decisión está en el diario |
| 9 | 🟡 | **Decide P-2** | La decisión está aceptada |

### Decisiones

**B-1. ¿Qué activos y cada cuánto?** El motor maneja un activo con datos diarios.
- Averigua: qué datos entrega gratis Alpaca y qué parte del mercado cubren.
- Cuidado con: operar más seguido. Los costos y los errores crecen con cada operación.

**B-2. ¿Qué idea se prueba?** Escribe primero **por qué** debería funcionar y qué resultado te haría abandonarla. Después mira los datos.
- Averigua: qué es el sobreajuste (*overfitting*) y qué es separar datos para diseñar y para evaluar.
- Cuidado con: probar 50 combinaciones y mostrar la mejor. Di siempre cuántas probaste.

**B-3. ¿Dónde corre el bot todos los días?** Un computador de la casa, un servidor o una tarea programada en la nube.
- Averigua: qué pasa si falla la luz o internet, dónde quedan las claves y cómo se enteran de un error.
- Cuidado con: horarios. La bolsa de Nueva York cambia de hora en el año y Colombia no.

**P-1. ¿Cómo se encuentra la placa en la foto?** Hoy se busca por color y forma. Se puede entrenar un detector, usar uno ya entrenado o pedirle a la persona que encuadre la placa.
- Averigua: la **licencia** de cada modelo y de cada conjunto de fotos. Algunas obligan a publicar todo tu código.
- Cuidado con: resolver con IA algo que quizá resuelve un recuadro en la pantalla.

**P-2. ¿De dónde sale la información oficial?** El RUNT pide placa y documento del propietario, y usa captcha. No lo vamos a evadir.
- Averigua: si existe un proveedor autorizado, qué cobra, qué exige la Ley 1581 de 2012 sobre datos personales y desde qué año un vehículo debe hacer la revisión técnico-mecánica.
- Cuidado con: páginas que imitan al RUNT o al SIMIT y cobran por algo gratuito.

---

## Cómo preguntarle a una IA

Sirve el plan gratuito de Claude o cualquier otra IA. Pregunta para entender, no para copiar.

**Para comparar opciones**

> Estoy decidiendo [decisión] para [proyecto en una frase]. Somos tres personas, el presupuesto es [X] y sabemos [Y]. Antes de recomendar, hazme las preguntas que necesites. Después compara tres opciones con costo, dificultad y qué puede salir mal.

**Para atacar tu propia idea**

> Voy a elegir [opción] porque [razones]. Dame los tres argumentos más fuertes en contra y dime qué prueba pequeña me mostraría que estoy equivocado.

**Para entender código**

> Explícame este archivo como a alguien que empieza. Luego hazme tres preguntas para comprobar que lo entendí. [pega el archivo]

**Reglas**

1. Precios, límites y leyes se confirman en la página oficial. Las IA se equivocan en eso con frecuencia.
2. En decisiones 🔴, pregúntale lo mismo a dos IA. Donde no coincidan, investiga tú.
3. Nunca pegues claves, movimientos reales, cédulas ni fotos de placas ajenas.
4. No subas código que no puedas explicar. En el Pull Request te van a preguntar.

---

## Orden sugerido

1. **Ambos:** tarea 1 de las dos rutas y elegir ruta.
2. **En paralelo:** Producto hasta la tarea 4, Datos hasta la 4.
3. **Reunión de los tres:** presentar F-1, F-2, B-1 y B-2, y aceptarlas o devolverlas con preguntas.
4. **Construir** según lo decidido.

## Tareas del líder

- [ ] Revisar y unir el Pull Request #2 con la base técnica
- [ ] Revisar el Pull Request #1 con quien lo propuso. Ambos cambian `finanzas/README.md`, así que el segundo en unirse tendrá un conflicto pequeño
- [ ] Crear un *issue* por cada tarea y asignarlo cuando elijan ruta
- [ ] Revisar cada Pull Request con preguntas antes que con correcciones
- [ ] Construir la parte pesada de F-2, F-3 y P-1 una vez aceptadas
- [ ] Mantener `CLAUDE.md` al día con cada decisión aceptada

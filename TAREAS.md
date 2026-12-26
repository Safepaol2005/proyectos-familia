# Tareas y decisiones

Cada persona tiene su archivo. Ahí está qué construir, en qué orden y qué decidir.

| Persona | Se encarga de | Archivo |
|---|---|---|
| Luis Esteban | La página de finanzas | [`tareas/luis-esteban.md`](tareas/luis-esteban.md) |
| Edicson | El lector de placas y las copias de seguridad | [`tareas/edicson.md`](tareas/edicson.md) |
| Líder | El bot trader, el servidor y la revisión de cambios | [`tareas/lider.md`](tareas/lider.md) |

## Empezar con tu Claude

**Si usas Claude Code:** clona el repositorio, abre Claude en esa carpeta y escribe:

> Soy [tu nombre]. Lee mis tareas y empecemos por la primera que esté pendiente.

**Si usas el chat gratuito de Claude u otra IA:** descarga tu archivo de `tareas/` con el botón *Download raw file* de GitHub, adjúntalo y escribe:

> Este es mi plan de trabajo. Guíame en la primera tarea pendiente, un paso a la vez. Pregúntame qué sé antes de explicar y no decidas por mí lo que dice "Decisión".

Adjunta también los archivos de código que mencione la tarea.

## Cómo se toma una decisión

1. Copia [`docs/decisiones/0000-plantilla.md`](docs/decisiones/0000-plantilla.md) con el código de la decisión, por ejemplo `docs/decisiones/F-3-privacidad.md`. Mira [`F-2-postgres.md`](docs/decisiones/F-2-postgres.md) como ejemplo.
2. Investiga al menos dos opciones y **prueba con tus manos** la que prefieras, aunque sea en pequeño.
3. Abre un Pull Request solo con ese archivo. Se discute ahí.
4. Cuando se acepte, se construye. Antes no.

## Cómo preguntarle a una IA

Pregunta para entender, no para copiar.

**Para comparar opciones**

> Estoy decidiendo [decisión] para [proyecto en una frase]. Somos tres personas, el presupuesto es [X] y sabemos [Y]. Antes de recomendar, hazme las preguntas que necesites. Después compara tres opciones con costo, dificultad y qué puede salir mal.

**Para atacar tu propia idea**

> Voy a elegir [opción] porque [razones]. Dame los tres argumentos más fuertes en contra y dime qué prueba pequeña me mostraría que estoy equivocado.

**Para entender código**

> Explícame este archivo como a alguien que empieza. Luego hazme tres preguntas para comprobar que lo entendí.

**Reglas**

1. Precios, límites y leyes se confirman en la página oficial. Las IA se equivocan en eso con frecuencia.
2. En las decisiones 🔴, pregúntale lo mismo a dos IA. Donde no coincidan, investiga tú.
3. Nunca pegues claves, movimientos reales, cédulas ni fotos de placas ajenas.
4. No subas código que no puedas explicar. En el Pull Request te van a preguntar.

**Nivel de las tareas:** 🟢 para empezar · 🟡 pide investigar · 🔴 pide probar varias opciones.

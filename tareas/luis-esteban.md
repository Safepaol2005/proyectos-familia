# Tareas de Luis Esteban: la página de finanzas

**Meta:** que cualquiera de la familia registre un gasto desde el celular en menos de 15 segundos y todos vean los mismos datos.

## Lo que ya existe

- Tu plan, en el [Pull Request #1](https://github.com/Safepaol2005/proyectos-familia/pull/1): secciones, semana, categorías, corregir y borrar. Sigue siendo la guía de diseño.
- Un servidor que valida, guarda en Postgres y calcula resúmenes. Tu página le pide los datos con `fetch`.
- La carpeta `finanzas/web/`. Todo lo que pongas ahí, el servidor lo muestra.

**Qué cambia de tu plan:** los movimientos ya no van en `localStorage`, porque cada navegador tendría datos distintos. La razón completa está en [`F-2-postgres.md`](../docs/decisiones/F-2-postgres.md).

| Lo que necesitas | Ruta |
|---|---|
| Agregar desde el formulario | `POST /api/movimientos` |
| Agregar con una frase | `POST /api/frases` |
| Lista de la semana | `GET /api/movimientos?desde=…&hasta=…` |
| Totales, saldo y categorías | `GET /api/resumen?desde=…&hasta=…` |
| Corregir y borrar | `PUT` y `DELETE /api/movimientos/{id}` |

Sin fechas, responde con la semana actual, de lunes a domingo.

## Tareas

- [ ] **1. 🟢 Enciende el proyecto.** Instala Docker Desktop, copia `.env.example` como `.env`, pon una clave y corre `docker compose up --build`. Abre `http://localhost:8000/docs` y registra 5 movimientos inventados.
  *Lista cuando:* explicas en un *issue* qué hace cada contenedor de `compose.yml`.
- [ ] **2. 🟢 Actualiza tu plan** en el Pull Request #1: cambia `localStorage` por las rutas de arriba.
  *Lista cuando:* el Pull Request está aceptado y unido.
- [ ] **3. 🟢 Muestra los datos.** Una página en `finanzas/web/` que lea la lista y el resumen de la semana, sin formulario todavía.
  *Lista cuando:* los totales coinciden con los de `/docs`.
- [ ] **4. 🟡 Decisión F-4** (abajo).
- [ ] **5. 🟡 Registra, corrige y borra** desde la página. Muestra el mensaje del servidor cuando algo está mal.
  *Lista cuando:* al escribir "gasté en almuerzo", la persona entiende qué le faltó.
- [ ] **6. 🟡 Pruébala con 3 personas** de la familia en su celular. No les expliques nada y mira dónde se detienen.
  *Lista cuando:* hay un resumen con los tres problemas principales, sin nombres ni valores reales.
- [ ] **7. 🔴 Decisión F-3** y construirla con el líder.
- [ ] **8. 🟢 Enséñale frases nuevas** a `finanzas/src/finanzas/interprete.py` con lo que escribieron en la tarea 6.
  *Lista cuando:* cada frase es un caso en `test_finanzas.py` y las pruebas pasan.

## Decisiones

**F-4. ¿Con qué se construye la página?** HTML, CSS y JavaScript sin nada más, o una herramienta como React, Vue o Svelte.
- Averigua: qué ganas y qué tienes que aprender antes de ver la primera pantalla.
- Cuidado con: elegir por popularidad. Son pocas pantallas y tres personas.

**F-3. ¿Qué ve y qué puede cambiar cada persona?** Hoy cada una entra con su usuario, pero todas ven y pueden borrar todo.
- Averigua: qué prefiere la familia, qué pasa con un gasto que pagan entre dos y si conviene guardar quién cambió qué.
- Cuidado con: esconder un dato en la página y creer que está protegido. Si el servidor lo entrega, cualquiera lo puede ver.

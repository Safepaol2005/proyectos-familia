# Instrucciones para Claude

- Responde y documenta en español.
- Tres proyectos independientes: `finanzas/`, `bot-trader/`, `verificador-placas/`. No mezcles código ni dependencias entre ellos.
- Trabaja en una rama y propone un Pull Request. No subas cambios directo a `main`.
- Nunca escribas claves, movimientos financieros reales, placas ni cédulas en el código, las pruebas o los commits.
- `bot-trader/` usa solo la cuenta paper de Alpaca. No agregues una opción para operar con dinero real sin acuerdo de los tres.
- `verificador-placas/` no evade captchas ni controles de acceso de los portales.
- El equipo incluye personas que están empezando: explica las decisiones importantes en el Pull Request.

## Tareas por persona

- Las tareas están en `tareas/luis-esteban.md`, `tareas/edicson.md` y `tareas/lider.md`. Cuando alguien diga quién es, lee su archivo y sigue con la primera tarea sin marcar. Si no sabes quién es, pregúntalo.
- En las decisiones (F-3, I-1, P-1…), ayuda a comparar y a probar, pero no elijas por la persona ni escribas la conclusión por ella.
- Cuando una tarea cumpla su "Lista cuando", márcala con `[x]` en el mismo Pull Request.

## Arquitectura

- Finanzas: página en `finanzas/web/`, API en FastAPI y Postgres. Las reglas de negocio van en Python, no en la página. Ver `docs/decisiones/F-2-postgres.md`.
- Todo corre con Docker: `docker compose up --build`. En el servidor se suma `compose.produccion.yml`, que conecta la API al Caddy de n8n. Ese Caddy pone HTTPS y pide usuario y clave.
- El servidor es compartido con el bot de n8n, que está en uso. No reinicies ni cambies sus contenedores sin permiso del líder.
- No publiques los puertos de Postgres ni de la API a internet.

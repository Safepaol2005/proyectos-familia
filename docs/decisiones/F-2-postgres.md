# F-2: los datos viven en Postgres, en un servidor propio

- **Quién propone:** el líder
- **Fecha:** 2026-12-25
- **Estado:** aceptada

## Problema

Todos deben ver los mismos gastos desde su celular. Un archivo SQLite vive en un solo computador, y `localStorage` en un solo navegador.

## Opciones

| Opción | A favor | En contra |
|---|---|---|
| `localStorage` | No necesita servidor | Cada navegador tiene datos distintos y se pierden al borrarlos |
| SQLite en el servidor | Un solo archivo, fácil de copiar | Menos práctica para aprender lo que se usa en el trabajo |
| **Postgres en el servidor** | Compartida, varias personas a la vez | Hay que mantenerla y hacer copias |

## Decisión

Postgres dentro de Docker, en el servidor de DigitalOcean que ya tenemos. También queremos practicar Docker y Postgres.

## Consecuencias

- La página de finanzas habla con la API y no guarda movimientos en el navegador.
- Las reglas de negocio quedan en Python. La página no las repite.
- Las copias de seguridad son responsabilidad nuestra: ver la decisión I-1.

## Qué nos haría cambiar de opinión

Que mantener el servidor nos quite más tiempo que construir. En ese caso, una base administrada por DigitalOcean usa el mismo código: solo cambia `DATABASE_URL`.

# F-2: Guardar los datos en SQLite

- **Quién propone:** Luis Esteban
- **Fecha:** 2026-12-25
- **Estado:** propuesta

## Problema

Todas las personas deben ver los mismos datos y hay que poder recuperarlos si se daña el equipo. Depende de F-1.

## Opciones

| Opción | A favor | En contra | Costo mensual |
|---|---|---|---|
| SQLite en un servidor | Ya está programado y es un solo archivo | El servidor necesita disco que no se borre y copias de seguridad | Por averiguar |
| SQLite en un computador de la casa | Sin pago de alojamiento | Debe estar encendido y ser accesible desde internet por HTTPS para WhatsApp | 0 sin contar electricidad |
| Base de datos en la nube | No depende de un equipo propio | Hay que escribir otro repositorio; los planes gratuitos tienen límites | Por averiguar |

## Prueba

**Pendiente.** Registrar movimientos inventados, hacer una copia del archivo y comprobar que se puede restaurar.

## Decisión

Usar SQLite, con un solo archivo central. Falta elegir en qué equipo se aloja. La base de datos no se sube al repositorio.

## Qué nos haría cambiar de opinión

- No conseguimos un equipo o servidor que esté siempre disponible.
- Se pierde información o las copias no se pueden restaurar.

## Fuentes

- `finanzas/src/finanzas/repositorio.py` (rama `base/nucleos-y-tareas`, PR #2)
- Qué le preguntaste a la IA y en qué se equivocó o qué tuviste que corregir: Claude ayudó a redactar. Falta anotar las correcciones después de revisar.

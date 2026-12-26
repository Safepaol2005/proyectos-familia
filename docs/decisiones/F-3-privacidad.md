# F-3: Los datos de la casa son compartidos

- **Quién propone:** Luis Esteban
- **Fecha:** 2026-12-25
- **Estado:** propuesta

## Problema

Hay que definir qué ve cada persona.

## Opciones

| Opción | A favor | En contra | Costo mensual |
|---|---|---|---|
| Todo compartido | Simple y todos ven el mismo resumen | Nadie tiene gastos privados | 0 adicional |
| Todo privado | Protege la privacidad | No sirve para ver las cuentas de la casa | 0 adicional |
| Mezcla | Permite ambas cosas | Más reglas y más pruebas | 0 adicional |

## Prueba

**Pendiente.** Confirmar con las demás personas y probar que alguien sin usuario y clave no puede ver ni registrar nada.

## Decisión

Los datos de la casa son compartidos entre las personas autorizadas. Cada movimiento guarda quién lo registró. Aquí solo se anotan gastos e ingresos de la casa, no los personales.

## Qué nos haría cambiar de opinión

- Alguien necesita registrar gastos que los demás no vean.

## Fuentes

- `finanzas/src/finanzas/modelo.py` (el campo `persona`, PR #2)
- Qué le preguntaste a la IA y en qué se equivocó o qué tuviste que corregir: Claude ayudó a redactar. Falta anotar las correcciones después de revisar.

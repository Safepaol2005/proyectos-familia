# F-1: Registrar los gastos e ingresos desde una página web

- **Quién propone:** Luis Esteban
- **Fecha:** 2026-12-25
- **Estado:** propuesta

## Problema

Hay que definir por dónde registra cada persona sus gastos e ingresos. Si no se decide, no se puede construir la interfaz ni resolver dónde viven los datos (F-2).

## Opciones

| Opción | A favor | En contra | Costo mensual |
|---|---|---|---|
| Página web | Permite ver la semana, corregir y borrar en una tabla | Hay que alojarla y, sin trabajo adicional, necesita conexión con el servidor | 0 en un computador de la casa (sin contar electricidad); en internet, por averiguar |
| Bot de Telegram | La plataforma de bots es gratuita y se registra escribiendo una frase | Todos deben usar Telegram; necesita un programa encendido y conexión | 0 por el bot; el alojamiento es aparte |
| WhatsApp | Es una aplicación conocida | Configuración más exigente y requiere medio de pago al superar el cupo gratuito | 1.000 respuestas gratis al mes por número y luego se cobra (fuente no oficial; falta confirmar la tarifa de Colombia) |

## Prueba

**Pendiente.** Todavía no se ha probado ninguna opción, así que la decisión no se puede aceptar.

1. Dibujar la pantalla para registrar, corregir y ver la semana.
2. Pedirle a otra persona que registre un gasto inventado sin explicarle nada.
3. Anotar cuánto tardó (la meta es menos de 15 segundos) y dónde se confundió.

## Decisión

Se propone una página web, porque el resumen semanal y la corrección de movimientos son más claros en una tabla que en un chat. La página usaría el núcleo en Python por medio de un servidor, para no repetir en JavaScript la validación, el guardado ni los resúmenes.

## Qué nos haría cambiar de opinión

- La familia deja de registrar porque abrir la página es más lento que escribir un mensaje.
- Se necesita registrar fuera de casa y alojar la página cuesta más de lo que podemos pagar.

## Fuentes

- Telegram: https://core.telegram.org/bots
- WhatsApp (no oficial): https://uppu.net/en/blog/whatsapp-pricing-october-2026
- Qué le preguntaste a la IA y en qué se equivocó o qué tuviste que corregir: se le pidió a Claude proponer una respuesta para F-1. Falta anotar las correcciones después de revisarla y confirmar los costos.

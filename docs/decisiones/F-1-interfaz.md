# F-1: Registrar los gastos e ingresos por WhatsApp

- **Quién propone:** Luis Esteban
- **Fecha:** 2026-12-25
- **Estado:** propuesta

## Problema

Hay que definir por dónde registra cada persona sus gastos e ingresos. Sin esto no se puede construir la interfaz.

## Opciones

| Opción | A favor | En contra | Costo mensual |
|---|---|---|---|
| WhatsApp | Es una aplicación conocida y se registra escribiendo una frase | Exige cuenta de desarrollador y portafolio de negocio en Meta, y un servidor con HTTPS siempre disponible; los mensajes pasan por Meta | 1.000 respuestas gratis al mes por número y luego se cobra (fuente no oficial; falta confirmar). Alojamiento por averiguar |
| Bot de Telegram | La plataforma de bots es gratuita y la configuración es más sencilla | Todos deben usar Telegram | 0 por el bot; el alojamiento es aparte |
| Página web | Muestra la semana y permite corregir en una tabla | Hay que abrir una página cada vez | Alojamiento por averiguar |

## Prueba

**Pendiente.** No se ha probado.

1. Con el número de prueba de Meta, enviar "gasté 25.000 en almuerzo" y recibir la confirmación.
2. Pedirle a otra persona que registre un gasto inventado sin explicarle nada y medir el tiempo (meta: menos de 15 segundos).
3. Probar cómo corrige, borra y pide el resumen de la semana.

## Decisión

Registrar por WhatsApp, usando el núcleo en Python para entender, guardar y resumir. El sistema solo atenderá los números autorizados de la familia, guardados en `.env` y nunca en el repositorio.

## Qué nos haría cambiar de opinión

- La verificación o la configuración de Meta no se puede completar.
- El costo mensual supera lo que podemos pagar.
- Corregir o revisar la semana en el chat resulta muy difícil.

## Fuentes

- Meta: https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started
- Precios (no oficial): https://uppu.net/en/blog/whatsapp-pricing-october-2026
- Qué le preguntaste a la IA y en qué se equivocó o qué tuviste que corregir: Claude ayudó a redactar. Falta anotar las correcciones después de revisar.

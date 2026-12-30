# Experimento 1: ¿alguna estrategia del bot intradía tiene ventaja?

Este documento se escribió y se subió **antes** de correr el estudio. Los criterios no se cambian después de ver los resultados. Si algo se agrega más tarde, se marca como exploratorio y no cuenta para el veredicto.

## Qué ya sabíamos al escribirlo

- Los parámetros actuales salieron de probar 60 combinaciones (16 en SPY, 16 en QQQ, 12 en BTC, 8 en GLD y 8 en USO) sobre unos seis meses, entre enero y julio de 2026. Se eligió la mejor de cada una.
- Ya vimos lo que pasó en 2026, sobre todo desde agosto. **2026 no sirve como evidencia.**
- No hemos mirado nada anterior a diciembre de 2025.

## Parte A: la historia

**Pregunta.** Con los parámetros actuales, sin tocarlos, ¿cada estrategia gana algo que no se explique por tener el activo?

**Datos.** Velas de Alpaca de la misma fuente que usa el bot (IEX), desde la primera disponible. Ajustadas por divisiones de acciones, sin dividendos.

| Periodo | Uso |
|---|---|
| Inicio a 31 de diciembre de 2025 | **Prueba principal.** Los parámetros se eligieron sin ver estos datos |
| 1 de enero de 2026 en adelante | Solo para comprobar que el simulador coincide con `repetir.py` |

**Simulación.** Las mismas reglas del bot corregido: velas cerradas, compra en la siguiente apertura disponible, solo con la bolsa abierta, 20 % del capital con tope de 20.000 dólares y pérdida máxima de 1 % del capital. Costo por orden: 0,05 % en acciones y 0,25 % en BTC.

**Medida principal.** El *alfa*: lo que queda del rendimiento diario después de descontar cuánto se movió el activo. Una estrategia que solo gana cuando sube el mercado tiene alfa cero.

**Criterios. Una estrategia pasa si cumple los cinco:**

1. Alfa mayor que cero con p < 0,05, usando errores Newey-West de 10 días y corrección de Holm por las cinco pruebas.
2. *Deflated Sharpe Ratio* de 0,95 o más. Descuenta que se probaron muchas combinaciones.
3. Probabilidad de sobreajuste (PBO, por validación cruzada combinatoria) de 0,20 o menos, sobre las mismas combinaciones que se probaron al elegir los parámetros.
4. Alfa positivo en al menos 60 % de los años.
5. Alfa positivo con el doble de costos.

**También se reporta, sin decidir nada con ello:** intervalo de confianza de 95 % por *bootstrap* de bloques, peor caída, operaciones, resultado sin la pérdida máxima y cuántos meses en vivo harían falta para confirmar el resultado.

**Cómo se lee.** "No pasa" significa que no hay evidencia suficiente, no que se demostró que pierde. El intervalo de confianza dice cuánta duda queda.

## Parte B: los dos bots en vivo

| | |
|---|---|
| Inicio | 30 de diciembre de 2026 |
| Bot anterior | SPY, QQQ, GLD, USO, en la primera cuenta simulada |
| Bot corregido | SPY y QQQ, en la segunda cuenta simulada |
| Referencia | Comprar y mantener SPY y QQQ con el mismo dinero, calculado con los precios |
| Qué se compara | Solo SPY y QQQ |
| Medidas | Ganancia, peor caída, operaciones, errores, y diferencia entre el precio esperado y el obtenido |

**Reglas**

- No se cambia ningún parámetro mientras dure. Un error de programación sí se corrige, se anota aquí con fecha y la comparación empieza de nuevo.
- A finales de enero se revisa solo si funcionan bien, no cuál gana.
- A finales de marzo se comparan los resultados.
- Con unas 15 operaciones por bot, la prueba en vivo **no puede demostrar que una estrategia gana**. Sirve para saber si el bot hace en vivo lo mismo que en la simulación.

## Parte C: un agente que lea noticias

Queda para después, con una regla desde ya: **un modelo de lenguaje no se prueba con el pasado.** Pudo haber leído en su entrenamiento qué ocurrió después de cada noticia, y parecería adivino. Solo cuenta lo que decida en vivo, registrado antes de conocer el resultado, y comparado con la misma estrategia sin el agente.

## Cambios

Ninguno.

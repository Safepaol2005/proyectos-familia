# Experimento 1, parte A: resultados

**Ninguna de las cinco estrategias pasa.** Todas incumplen los cinco criterios del [protocolo](01-protocolo.md), que se publicó antes de correr el estudio.

Corrido el 29 de diciembre de 2026 (hora de Colombia) con [`estudio.py`](../intradia/bot/estudio.py).

| Activo | Historia usada | Operaciones | Gana | Alfa al año | Intervalo de 95 % | p (Holm) | DSR | PBO | Años con alfa positivo |
|---|---|---|---|---|---|---|---|---|---|
| *Criterio* | | | | *> 0* | | *< 0,05* | *≥ 0,95* | *≤ 0,20* | *≥ 60 %* |
| SPY | jul 2020 a dic 2025 | 131 | 61 % | −0,20 % | −1,05 % a +0,65 % | 1,00 | 0,01 | 0,36 | 50 % |
| QQQ | jul 2020 a dic 2025 | 142 | 61 % | −0,93 % | −2,27 % a +0,45 % | 1,00 | 0,00 | 0,61 | 33 % |
| BTC | ene 2021 a dic 2025 | 178 | 29 % | −3,90 % | −9,17 % a +1,12 % | 1,00 | 0,07 | 0,33 | 20 % |
| GLD | jul 2020 a dic 2025 | 21 | 38 % | −0,25 % | −1,67 % a +1,07 % | 1,00 | 0,75 | 0,46 | 50 % |
| USO | abr 2020 a dic 2025 | 47 | 21 % | −0,94 % | −3,79 % a +1,94 % | 1,00 | 0,40 | 0,35 | 33 % |

El alfa es sobre el capital total, con el 20 % invertido en cada operación. Con el doble de costos, el alfa es negativo en los cinco.

## Qué significa

- **SPY y QQQ aciertan 61 % de las veces y aun así no ganan.** Las pérdidas son más grandes que las ganancias.
- **En dinero simulado, algunas terminaron arriba:** GLD ganó 8.137 dólares, USO 5.650 y SPY 1.066. Pero fue por tener el activo mientras subía. Mantener la misma exposición habría dado lo mismo o más, y eso es lo que mide el alfa.
- **Hasta el mejor caso razonable es pequeño.** El extremo alto del intervalo en SPY es 0,65 % al año: unos 650 dólares sobre 100.000.
- **Los costos explican parte, no todo.** Sin ningún costo, SPY daría +0,28 % y BTC +0,52 % al año; QQQ, GLD y USO seguirían en negativo.
- **La pérdida máxima por operación no mejora el resultado en general.** Ayudó un poco en SPY y empeoró QQQ, BTC y USO. Sigue siendo útil como protección contra un accidente, no como fuente de ganancia.

## Qué no significa

- No demuestra que las estrategias pierdan. Los intervalos incluyen el cero.
- GLD tiene 21 operaciones: es muy poco para concluir algo.
- No dice nada de otras ideas, solo de estas cinco.

## Límites

- La fuente IEX recoge una parte pequeña de lo que se negocia. Es la misma que usa el bot, pero no es el mercado completo.
- No cuenta dividendos ni los intereses que daría el dinero sin invertir. Lo segundo favorecería a la estrategia, que pasa mucho tiempo sin comprar, pero ese dinero se ganaría igual sin ella.
- El DSR sale muy bajo en SPY en parte porque muchas de las otras combinaciones pierden bastante, y eso sube la vara. El veredicto no depende de él: falla los otros cuatro criterios.
- Revisa la pérdida máxima cada 15 minutos; el bot, cada minuto.

## Cómo se comprobó el simulador

- Da el mismo resultado que el código en vivo en 48 historias al azar.
- Desde el 12 de agosto de 2026 coincide con `repetir.py`: SPY +110 contra +107, QQQ −21 contra −23 y USO −2.820 contra −2.823. En BTC hace una operación más, porque no aplica el filtro que evita comprarlo cuando ya hay SPY y QQQ.
- Las fórmulas se probaron con casos de respuesta conocida: solo ruido, una ventaja real y una estrategia que solo copia al mercado.

**Un cambio durante la corrida.** El primer intento aceptaba señales con 45 minutos exactos de antigüedad, que el bot real rechaza. Se detectó en el cruce con `repetir.py`, antes de ver resultados de la prueba principal, y se corrigió. Los criterios no cambiaron.

## Qué sigue

1. Mantener la prueba en vivo (parte B). Ahora su pregunta es si el bot ejecuta bien, no si gana.
2. **No usar estas estrategias con dinero real.**
3. Para la decisión B-2, buscar una idea distinta en vez de ajustar los parámetros de estas. Escribir primero por qué debería funcionar y medirla con este mismo estudio.

## Repetirlo

```bash
docker compose run --rm trader python bot/estudio.py --datos /data/estudio
```

Descarga cinco años de precios. Tarda unos ocho minutos.

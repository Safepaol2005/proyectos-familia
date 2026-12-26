# Verificador de placas

Lee la placa de un auto o moto en una foto, pide confirmarla y guía a la persona para revisar SOAT, técnico-mecánica y multas en los sitios oficiales.

## Probarlo

```bash
cd verificador-placas
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
placas leer foto.jpg              # busca la placa en la foto
placas leer placa.jpg --recorte   # la foto muestra solo la placa
placas revisar ABC123 --soat 2027-03-01 --rtm 2026-11-20 --multas 0
pytest
```

## Qué tan bien lee

| Prueba con imágenes inventadas | Resultado |
|---|---|
| Placa ya recortada, con tipos de letra que el modelo no conocía (3.000) | 99,0 % de placas completas correctas |
| Placa dentro de una escena dibujada (1.000) | 76 % leídas bien, 24 % "no encontré la placa", ninguna leída mal |

**Todavía no se ha medido con fotos reales.** Todas las cifras son con placas dibujadas por computador, y en la calle va a fallar más. Medirlo es la tarea 6 de la Ruta Datos en [TAREAS.md](../TAREAS.md).

Debilidad conocida: encontrar la placa en autos amarillos o blancos, porque se busca por color.

## Volver a entrenar

```bash
pip install -e ".[entrenar]"
python -m placas.entrenar
```

Tarda alrededor de media hora en un computador sin tarjeta gráfica. Usa los tipos de letra instalados; con `--fuentes` puedes indicar otra carpeta.

## Cómo está hecho

| Archivo | Responsabilidad |
|---|---|
| `formato.py` | Qué es una placa válida: `ABC123` en carros, `ABC12D` en motos |
| `sintetico.py` | Dibujar placas inventadas para entrenar |
| `entrenar.py` | Entrenar y medir el modelo |
| `deteccion.py` | Encontrar y enderezar la placa en la foto |
| `lector.py` | Leer los seis caracteres y decir cuáles son dudosos |
| `revision.py` | Decir si los documentos están al día |

## Por qué no consulta los portales solo

La consulta del RUNT pide la placa **y el documento del propietario**, y usa captcha. No se evade. Por ahora la persona hace la consulta y escribe el resultado. La alternativa se investiga en la decisión P-2.

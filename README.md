# Proyectos familia

Repositorio privado con tres proyectos independientes. Cada uno vive en su carpeta y tiene su propio README.

| Carpeta | Qué hace | Estado |
|---|---|---|
| [`finanzas/`](finanzas/) | Registra gastos e ingresos a partir de frases | Funciona en la terminal. Falta la interfaz |
| [`bot-trader/`](bot-trader/) | Prueba estrategias y opera en la cuenta simulada de Alpaca | Motor listo. Falta conectarlo con claves y elegir estrategia |
| [`verificador-placas/`](verificador-placas/) | Lee la placa de una foto y guía la verificación | Modelo entrenado con placas inventadas. Falta medirlo con fotos reales |

**¿Primera vez aquí?** Lee [TAREAS.md](TAREAS.md) para elegir qué hacer y [CONTRIBUTING.md](CONTRIBUTING.md) para saber cómo subir cambios.

## Empezar

Necesitas Git y Python 3.11 o más nuevo.

```bash
git clone https://github.com/Safepaol2005/proyectos-familia.git
cd proyectos-familia/finanzas
```

Sigue el README de cada carpeta. Las claves van en variables de entorno, nunca en el código. En [`.env.example`](.env.example) está la lista.

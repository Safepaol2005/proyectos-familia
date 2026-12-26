# Proyectos familia

Repositorio privado con tres proyectos independientes. Cada uno vive en su carpeta y tiene su propio README.

| Carpeta | Qué hace | Estado |
|---|---|---|
| [`finanzas/`](finanzas/) | Registra gastos e ingresos compartidos | El servidor y la base funcionan. Falta la página |
| [`bot-trader/`](bot-trader/) | Prueba estrategias y opera en la cuenta simulada de Alpaca | Motor listo. Falta conectarlo con claves y elegir estrategia |
| [`verificador-placas/`](verificador-placas/) | Lee la placa de una foto y guía la verificación | Modelo entrenado con placas inventadas. Falta medirlo con fotos reales |

**¿Primera vez aquí?** Lee [TAREAS.md](TAREAS.md) para ver qué te toca y [CONTRIBUTING.md](CONTRIBUTING.md) para saber cómo subir cambios.

## Empezar

Necesitas Git y Docker Desktop.

```bash
git clone https://github.com/Safepaol2005/proyectos-familia.git
cd proyectos-familia
cp .env.example .env          # abre .env y pon una clave en POSTGRES_PASSWORD
docker compose up --build
```

Abre http://localhost:8000. Para subirlo al servidor, sigue [despliegue/README.md](despliegue/README.md).

Las claves van en `.env`, nunca en el código. Cada carpeta explica cómo trabajar sin Docker.

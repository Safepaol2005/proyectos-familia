# Subir el proyecto al servidor

El servidor ya tiene n8n con su propio Caddy. Finanzas usa ese mismo Caddy:

```
                         ┌─ bot.edificiocentralph.com ──────> n8n
internet ──443──> caddy ─┤
                         └─ finanzas.edificiocentralph.com ─> finanzas ──> db (Postgres propio)
```

> **No registren gastos reales hasta tener copias de seguridad.** Es la decisión I-1, en [`tareas/edicson.md`](../tareas/edicson.md).

> **n8n está en uso.** Solo el paso 5 lo interrumpe, unos segundos, y una única vez. Avísale a quien use el bot antes de correrlo.

## Una sola vez

1. **Dirección.** Donde administras `edificiocentralph.com`, crea un registro `A` con nombre `finanzas` hacia la IP del servidor. Espera a que responda antes del paso 6:

   ```bash
   getent hosts finanzas.edificiocentralph.com
   ```

2. **Código.** El repositorio es privado: crea en el servidor una [deploy key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys) de solo lectura.

   ```bash
   git clone git@github.com:Safepaol2005/proyectos-familia.git /opt/proyectos-familia
   cd /opt/proyectos-familia
   ```

3. **Configuración.** `RED_PROXY` es la red del Caddy de n8n.

   ```bash
   umask 077
   printf 'POSTGRES_PASSWORD=%s\nRED_PROXY=edificio-bot_default\nCOMPOSE_FILE=compose.yml:compose.produccion.yml\n' "$(openssl rand -hex 24)" > .env
   ```

   `COMPOSE_FILE` evita escribir los dos archivos en cada comando.

4. **Arranca y comprueba.**

   ```bash
   docker compose up --build -d --wait
   curl -s http://127.0.0.1:8000/salud
   ```

5. **Prepara Caddy.** Atendía solo a n8n, con un comando fijo que no admite más sitios. Este programa lo pasa a un archivo, `/root/edificio-bot/caddy/Caddyfile`. Recrea Caddy, pero no n8n ni su base. Si n8n no responde igual, vuelve a como estaba.

   ```bash
   bash despliegue/preparar-caddy.sh
   ```

6. **Publica el sitio.** El programa pide un nombre y una clave por persona. Guarda una copia del Caddyfile, agrega el sitio, recarga Caddy y comprueba que n8n siga igual. Si algo falla, deja todo como estaba.

   ```bash
   bash despliegue/publicar.sh
   ```

   Cada persona debería escribir su propia clave. Si no está, se puede agregar después.

## Agregar a otra persona

```bash
docker exec -it edificio-bot-caddy-1 caddy hash-password
```

Pide la clave y entrega un texto que empieza por `$2a$`. En el Caddyfile, dentro de `basic_auth`, agrega una línea con el nombre y ese texto. Edita con `nano`: un programa que reemplace el archivo por otro puede dejar a Caddy leyendo el viejo. Luego valida y recarga:

```bash
docker exec edificio-bot-caddy-1 caddy validate --config /etc/caddy/Caddyfile
docker exec edificio-bot-caddy-1 caddy reload --config /etc/caddy/Caddyfile
```

## Cada vez que haya cambios en `main`

```bash
cd /opt/proyectos-familia
git pull
docker compose up --build -d --wait
```

## Si algo falla

```bash
docker compose ps
docker compose logs --tail 50 finanzas
docker logs --tail 50 edificio-bot-caddy-1
```

**Para deshacer:** restaura la copia con `cat COPIA > Caddyfile`, recarga Caddy y corre `docker compose down`.

**Cuidado:** `docker compose down -v` borra la base de datos. Sin `-v`, los datos se conservan.

Cambiar `POSTGRES_PASSWORD` en `.env` después del primer arranque no cambia la clave de la base. Hay que cambiarla también dentro de Postgres.

# Subir el proyecto al servidor

El servidor ya tiene n8n con su propio Caddy. Finanzas usa ese mismo Caddy:

```
                         ┌─ bot.edificiocentralph.com ──────> n8n
internet ──443──> caddy ─┤
                         └─ finanzas.edificiocentralph.com ─> finanzas ──> db (Postgres propio)
```

> **No registren gastos reales hasta tener copias de seguridad.** Es la decisión I-1, en [`tareas/edicson.md`](../tareas/edicson.md).

> **n8n está en uso.** Ningún paso de esta guía apaga ni recrea sus contenedores. Si uno te lo pide, algo va mal: detente.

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

5. **Usuarios.** Cada persona escribe su propia clave. El comando la pide y entrega un texto cifrado que empieza por `$2a$`.

   ```bash
   docker exec -it edificio-bot-caddy-1 caddy hash-password
   ```

6. **Publica el sitio en Caddy.** Busca dónde está su archivo y haz una copia:

   ```bash
   docker inspect -f '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{println}}{{end}}' edificio-bot-caddy-1
   cp RUTA/Caddyfile RUTA/Caddyfile.antes-de-finanzas
   ```

   Agrega al final el contenido de [`bloque-caddy.txt`](bloque-caddy.txt) y cambia `USUARIOS_AQUI` por una línea por persona, por ejemplo `luis $2a$14$...`. No guardes esas líneas en el repositorio.

   Agrega el texto con `cat >>` o con `nano`. Un programa que reemplace el archivo por otro puede dejar a Caddy leyendo el viejo.

   ```bash
   docker exec edificio-bot-caddy-1 caddy validate --config /etc/caddy/Caddyfile
   docker exec edificio-bot-caddy-1 caddy reload --config /etc/caddy/Caddyfile
   ```

   Si `validate` falla, no sigas: restaura la copia. `reload` no corta n8n.

7. **Revisa los dos sitios.** El primero debe responder 401 y el segundo, igual que antes.

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' https://finanzas.edificiocentralph.com
   curl -s -o /dev/null -w '%{http_code}\n' https://bot.edificiocentralph.com/signin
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

**Para deshacer:** restaura con `cat Caddyfile.antes-de-finanzas > Caddyfile`, recarga Caddy y corre `docker compose down`.

**Cuidado:** `docker compose down -v` borra la base de datos. Sin `-v`, los datos se conservan.

Cambiar `POSTGRES_PASSWORD` en `.env` después del primer arranque no cambia la clave de la base. Hay que cambiarla también dentro de Postgres.

# Subir el proyecto al servidor

Así queda en DigitalOcean:

```
internet ──443──> caddy ──> finanzas ──> db (Postgres)
                  HTTPS y    API y        sin puerto
                  claves     página       hacia afuera
```

> **No registren gastos reales hasta tener copias de seguridad.** Es la decisión I-1, en `tareas/edicson.md`.

## Una sola vez

Entra al servidor por SSH.

1. **Revisa qué hay instalado.** Si algo ya usa los puertos 80 o 443, detente: Caddy no podrá arrancar y hay que decidir cómo conviven.

   ```bash
   docker compose version
   sudo ss -tlnp | grep -E ':(80|443) '
   ```

   Si falta Docker, sigue la [guía oficial para Ubuntu](https://docs.docker.com/engine/install/ubuntu/).

2. **Dale una dirección.** En tu dominio, crea un registro `A` que apunte a la IP del servidor, por ejemplo `finanzas.tudominio.com`. Caddy consigue el certificado HTTPS solo. Si no tienes dominio, sirve `finanzas.TU-IP.sslip.io` con la IP separada por guiones.

3. **Abre los puertos 80 y 443** en el firewall de DigitalOcean. Deja el 22 para SSH.

4. **Descarga el código.** El repositorio es privado: crea una [deploy key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys) de solo lectura.

   ```bash
   git clone git@github.com:Safepaol2005/proyectos-familia.git
   cd proyectos-familia
   ```

5. **Configura las claves.** Llena `POSTGRES_PASSWORD` y `SITIO`.

   ```bash
   cp .env.example .env
   chmod 600 .env
   nano .env
   ```

6. **Crea un usuario por persona.** El comando pide la clave y entrega un texto cifrado.

   ```bash
   docker run --rm -it caddy:2 caddy hash-password
   nano despliegue/usuarios.caddy
   ```

   Una línea por persona, con el nombre y el texto cifrado:

   ```
   luis $2a$14$...
   edicson $2a$14$...
   ```

7. **Arranca.**

   ```bash
   docker compose -f compose.yml -f compose.produccion.yml up --build -d --wait
   ```

## Cada vez que haya cambios en `main`

```bash
git pull
docker compose -f compose.yml -f compose.produccion.yml up --build -d --wait
```

Si cambias `usuarios.caddy`, reinicia Caddy:

```bash
docker compose -f compose.yml -f compose.produccion.yml restart caddy
```

## Si algo falla

```bash
docker compose -f compose.yml -f compose.produccion.yml ps
docker compose -f compose.yml -f compose.produccion.yml logs --tail 50 finanzas
```

**Cuidado:** `docker compose down -v` borra la base de datos. Sin `-v`, los datos se conservan.

Cambiar `POSTGRES_PASSWORD` en `.env` después del primer arranque no cambia la clave de la base. Hay que cambiarla también dentro de Postgres.

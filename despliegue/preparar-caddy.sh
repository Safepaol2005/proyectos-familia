#!/usr/bin/env bash
# Se corre UNA vez. Caddy atendía solo a n8n, con un comando fijo que no admite
# más sitios. Esto lo pasa a un Caddyfile para que publicar.sh pueda agregar otros.
#
# Recrea únicamente el contenedor de Caddy: n8n deja de responder unos segundos,
# pero no se reinicia. Si algo falla, vuelve a como estaba.
set -euo pipefail
# Los valores se pueden cambiar desde afuera; así lo hacen las pruebas de GitHub.
DIR=${DIR:-/root/edificio-bot}
BOT=${BOT:-bot.edificiocentralph.com}
DESTINO=${DESTINO:-n8n:5678}
OTRO=${OTRO:-https://bot.edificiocentralph.com/signin}
IMAGEN=${IMAGEN:-caddy:2.9-alpine}

fallar() { echo "ALTO: $*" >&2; exit 1; }
codigo() { curl -s ${CURL_EXTRA:-} -m 10 -o /dev/null -w '%{http_code}' "$1" || true; }

cd "$DIR"
unset COMPOSE_FILE
[ -f docker-compose.yml ] || fallar "no encuentro $DIR/docker-compose.yml"
for f in docker-compose.override.yml docker-compose.override.yaml compose.override.yml caddy; do
  [ ! -e "$f" ] || fallar "ya existe $DIR/$f. Revísalo antes de seguir."
done
# Si el archivo cambió desde que se encendió, recrear Caddy aplicaría también esos cambios.
actual=$(docker inspect -f '{{index .Config.Labels "com.docker.compose.config-hash"}}' "$(docker compose ps -q caddy)")
[ "$(docker compose config --hash caddy | awk '{print $2}')" = "$actual" ] \
  || fallar "docker-compose.yml no coincide con el Caddy que está corriendo"
ANTES=$(codigo "$OTRO")
[ "$ANTES" = 200 ] || fallar "n8n responde '$ANTES' y se esperaba 200. No es buen momento."

mkdir caddy
printf '%s {\n\treverse_proxy %s\n}\n' "$BOT" "$DESTINO" > caddy/Caddyfile
if ! docker run --rm -v "$PWD/caddy:/etc/caddy:ro" "$IMAGEN" caddy validate --config /etc/caddy/Caddyfile >/tmp/caddy-valida.log 2>&1; then
  tail -n 5 /tmp/caddy-valida.log; rm -r caddy; fallar "Caddy no aceptó el archivo. No cambié nada."
fi
# Compose suma este archivo solo; el original queda intacto.
cat > docker-compose.override.yml <<'YML'
services:
  caddy:
    command: caddy run --config /etc/caddy/Caddyfile --adapter caddyfile
    volumes:
      - ./caddy:/etc/caddy:ro
YML

docker compose up -d --no-deps caddy || true
for _ in $(seq 15); do
  r=$(codigo "$OTRO"); [ "$r" = "$ANTES" ] && break; sleep 2
done
if [ "$r" != "$ANTES" ]; then
  docker compose logs --tail 10 caddy || true
  rm docker-compose.override.yml; rm -r caddy
  docker compose up -d --no-deps caddy
  sleep 5
  fallar "n8n respondía $ANTES y con el cambio '$r'. Volví a como estaba; ahora responde $(codigo "$OTRO")."
fi
echo "LISTO: n8n sigue respondiendo $r. Ahora corre publicar.sh"
echo "Para deshacer: borra docker-compose.override.yml y corre 'docker compose up -d --no-deps caddy' en $DIR"

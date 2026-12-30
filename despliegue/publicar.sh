#!/usr/bin/env bash
# Agrega finanzas al Caddy de n8n sin apagarlo. Si algo falla, deja todo como estaba.
set -euo pipefail
# Los valores se pueden cambiar desde afuera; así lo hacen las pruebas de GitHub.
SITIO=${SITIO:-finanzas.edificiocentralph.com}
URL=${URL:-https://$SITIO}
OTRO=${OTRO:-https://bot.edificiocentralph.com/signin}
CADDY=${CADDY:-edificio-bot-caddy-1}
BLOQUE="$(cd "$(dirname "$0")" && pwd)/bloque-caddy.txt"
CONF=/etc/caddy/Caddyfile

fallar() { echo "ALTO: $*" >&2; exit 1; }
codigo() { curl -s ${CURL_EXTRA:-} -m 10 -o /dev/null -w '%{http_code}' "$@" || true; }

curl -sf -m 5 http://127.0.0.1:8000/salud >/dev/null || fallar "finanzas no responde. Corre antes: docker compose up --build -d --wait"
getent ahostsv4 "$SITIO" >/dev/null || fallar "el DNS de $SITIO todavía no responde. Intenta más tarde."
ARCHIVO=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/etc/caddy/Caddyfile"}}{{.Source}}{{end}}{{if eq .Destination "/etc/caddy"}}{{.Source}}/Caddyfile{{end}}{{end}}' "$CADDY")
[ -n "$ARCHIVO" ] && [ -f "$ARCHIVO" ] || fallar "$CADDY no usa un Caddyfile propio. Corre antes: bash despliegue/preparar-caddy.sh"
if grep -q "$SITIO" "$ARCHIVO"; then fallar "$SITIO ya está en $ARCHIVO"; fi
ANTES=$(codigo "$OTRO")
echo "Caddyfile: $ARCHIVO"
echo "n8n responde $ANTES"

USUARIOS=""
while true; do
  read -rp "Nombre de usuario (Enter para terminar): " nombre
  [ -n "$nombre" ] || break
  [[ $nombre =~ ^[a-z0-9-]+$ ]] || { echo "Usa solo minúsculas, números y guion."; continue; }
  if grep -qP "^\t\t$nombre " <<<"$USUARIOS"; then echo "$nombre ya está. Escribe otro, o Enter para terminar."; continue; fi
  read -rsp "Clave de $nombre, mínimo 12 caracteres (no se ve al escribir): " c1; echo
  read -rsp "Repítela: " c2; echo
  [ "$c1" = "$c2" ] || { echo "No coinciden."; continue; }
  [ ${#c1} -ge 12 ] || { echo "Usa al menos 12 caracteres."; continue; }
  cifrada=$(printf '%s\n' "$c1" | docker exec -i "$CADDY" caddy hash-password | tail -n 1 | tr -d '\r')
  [[ $cifrada == '$2'* ]] || fallar "Caddy no pudo cifrar la clave"
  USUARIOS+="${USUARIOS:+$'\n'}"$'\t\t'"$nombre $cifrada"
  echo "Listo, $nombre quedó agregado. Si no falta nadie más, pulsa Enter."
done
unset c1 c2
[ -n "$USUARIOS" ] || fallar "hace falta al menos un usuario"

COPIA="$ARCHIVO.antes-de-finanzas-$(date +%Y%m%d-%H%M%S)"
cp -p "$ARCHIVO" "$COPIA"
deshacer() {
  cat "$COPIA" > "$ARCHIVO"   # cat y no mv: conserva el archivo que Caddy tiene montado
  docker exec "$CADDY" caddy reload --config "$CONF" >/dev/null 2>&1 || true
  fallar "$1. Dejé el Caddyfile como estaba."
}
USUARIOS="$USUARIOS" SITIO="$SITIO" awk '
  /USUARIOS_AQUI/ { print ENVIRON["USUARIOS"]; next }
  /^finanzas\.edificiocentralph\.com / { print ENVIRON["SITIO"] " {"; next }
  { print }' "$BLOQUE" >> "$ARCHIVO"
docker exec "$CADDY" caddy validate --config "$CONF" >/tmp/caddy-valida.log 2>&1 \
  || { tail -n 5 /tmp/caddy-valida.log; deshacer "Caddy no aceptó el cambio"; }
docker exec "$CADDY" caddy reload --config "$CONF" >/tmp/caddy-recarga.log 2>&1 \
  || { tail -n 5 /tmp/caddy-recarga.log; deshacer "Caddy no pudo recargar"; }

DESPUES=$(codigo "$OTRO")
[ "$DESPUES" = "$ANTES" ] || deshacer "n8n respondía $ANTES y ahora $DESPUES"
echo "n8n sigue respondiendo $DESPUES"
echo "Esperando el certificado HTTPS..."
for _ in $(seq 20); do
  r=$(codigo "$URL"); [ "$r" = 401 ] && break; sleep 5
done
if [ "$r" = 401 ]; then
  echo "LISTO: $URL pide usuario y clave."
else
  FALTA=1
  echo "El sitio respondió '$r' en vez de 401. n8n está bien."
  echo "Mira: docker logs --tail 30 $CADDY"
fi
echo "Copia del archivo anterior: $COPIA"
exit "${FALTA:-0}"

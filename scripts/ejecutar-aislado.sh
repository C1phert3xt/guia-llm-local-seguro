#!/usr/bin/env bash
# Ejecuta un GGUF en un contenedor sin red, sin privilegios y con el modelo en solo lectura.
#   chat:     conversación en la terminal
#   servidor: API por un socket Unix, sin abrir ningún puerto
set -euo pipefail

if [[ $# -lt 2 || ! $1 =~ ^(chat|servidor)$ || ! -f $2 ]]; then
  echo "Uso: $0 chat|servidor RUTA/modelo.gguf [opciones de llama.cpp]" >&2
  exit 2
fi
modo=$1
modelo=$(realpath "$2")
shift 2

opciones=(
  --rm --network none --read-only --tmpfs /tmp
  --cap-drop ALL --security-opt no-new-privileges
  --user "$(id -u):$(id -g)" --env HOME=/tmp
  --memory "${MEMORIA:-8g}" --pids-limit 256
  --volume "$modelo:/m/modelo.gguf:ro"
)
# DOCKER_EXTRA permite añadir opciones, por ejemplo: DOCKER_EXTRA="--gpus all"
read -ra extra <<<"${DOCKER_EXTRA:-}"

if [[ $modo == chat ]]; then
  exec docker run -it "${opciones[@]}" "${extra[@]}" \
    "${IMAGEN:-ghcr.io/ggml-org/llama.cpp:light}" -m /m/modelo.gguf "$@"
fi

zocalo=${ZOCALO:-$PWD/socket-llm}
mkdir -p "$zocalo"
chmod 700 "$zocalo"
if curl -s -o /dev/null --unix-socket "$zocalo/llama.sock" http://localhost/health; then
  echo "ERROR: ya hay un servidor en $zocalo/llama.sock" >&2
  exit 1
fi
rm -f "$zocalo/llama.sock"  # resto de una ejecución anterior
echo "API en $zocalo/llama.sock (Ctrl+C para detener)"
exec docker run "${opciones[@]}" --volume "$zocalo:/run/llm" "${extra[@]}" \
  "${IMAGEN:-ghcr.io/ggml-org/llama.cpp:server}" \
  -m /m/modelo.gguf --host /run/llm/llama.sock "$@"

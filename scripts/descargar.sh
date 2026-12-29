#!/usr/bin/env bash
# Descarga UN archivo de un commit concreto de Hugging Face, verifica su hash
# y añade una línea al inventario.
set -euo pipefail

if [[ $# -ne 4 ]]; then
  echo "Uso: $0 ORG/REPO COMMIT ARCHIVO CARPETA" >&2
  exit 2
fi
repo=$1 commit=$2 archivo=$3 carpeta=$4
inventario=${INVENTARIO:-inventario-modelos.csv}

if [[ ! $commit =~ ^[0-9a-f]{40}$ ]]; then
  echo "ERROR: se requiere el commit completo de 40 caracteres, no una rama ni una etiqueta." >&2
  exit 2
fi
case $archivo in
  *.gguf|*.safetensors) ;;
  *) echo "ERROR: solo se aceptan .gguf y .safetensors." >&2; exit 2 ;;
esac

hf download "$repo" "$archivo" --revision "$commit" --local-dir "$carpeta"

# "hf cache verify" termina bien aunque no compruebe ningún archivo,
# así que se exige que haya comprobado al menos uno.
salida=$(hf cache verify "$repo" --revision "$commit" --local-dir "$carpeta" --format json)
comprobados=$(jq -r '.checked // 0' <<<"$salida")
if [[ ! -f $carpeta/$archivo || $comprobados -lt 1 ]]; then
  echo "ERROR: no se comprobó ningún archivo." >&2
  exit 1
fi

hash=$(sha256sum "$carpeta/$archivo" | cut -d' ' -f1)
[[ -f $inventario ]] || echo "fecha,repositorio,commit,archivo,sha256,licencia,revisado_por,plantilla_revisada,uso" > "$inventario"
echo "$(date +%F),$repo,$commit,$archivo,$hash,PENDIENTE,PENDIENTE,PENDIENTE,PENDIENTE" >> "$inventario"

echo "OK: el archivo coincide con el publicado en ese commit."
echo "sha256: $hash"
echo "Campos PENDIENTE por completar en $inventario"

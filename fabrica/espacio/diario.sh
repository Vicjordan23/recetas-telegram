#!/bin/bash
# Lo llaman los flujos de GitHub de las 4 webs: instala lo que hace falta y prepara el reel del espacio de hoy.
#   bash fabrica/espacio/diario.sh <chollesla|recetas|voltio|brico> <carpeta de vídeos> [AAAA-MM-DD]
# La clave de voz llega en GEMINI_API_KEY (sin ella habla la voz gratuita de Edge). Si falla, quien llama sigue con sus reels de producto.
set -eo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; NODO="${RUNNER_TEMP:-/tmp}/node"
command -v ffmpeg > /dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg; }
pip install --quiet numpy scipy edge-tts imageio-ffmpeg tzdata
if ! node -e "require('playwright')" 2> /dev/null; then
  mkdir -p "$NODO"; (cd "$NODO"; npm init -y > /dev/null; npm i --silent playwright; npx playwright install --with-deps chromium > /dev/null)
  export NODE_PATH="$NODO/node_modules"
fi
if [ -n "$GEMINI_API_KEY" ] && [ ! -e ~/.fabrica/gemini.txt ]; then mkdir -p ~/.fabrica; printf '%s' "$GEMINI_API_KEY" | tr ', ' '\n\n' > ~/.fabrica/gemini.txt; fi
timeout 1200 python3 "$AQUI/diario.py" "$@"

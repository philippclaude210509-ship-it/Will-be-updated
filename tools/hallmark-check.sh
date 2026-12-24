#!/usr/bin/env bash
# Hallmark-Prüfung mit echtem Browser (Handy bis Desktop), auch in Claude-Cloud-Sessions.
# Aufruf: tools/hallmark-check.sh pfad/zur/index.html --genre editorial|playful
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/hallmark-check"
mkdir -p "$CACHE"
if [ ! -d "$CACHE/node_modules/puppeteer-core" ]; then
  npm install --prefix "$CACHE" --ignore-scripts --no-audit --no-fund --silent puppeteer-core@26.3.0
fi
export HALLMARK_PUPPETEER="$CACHE"
# Chromium verweigert den Start als root ohne --no-sandbox. Nur in diesem Fall abschalten.
CLOUD_CHROME=/opt/pw-browsers/chromium
if [ -z "${CHROME_PATH:-}" ] && [ -x "$CLOUD_CHROME" ]; then
  if [ "$(id -u)" = 0 ]; then
    printf '#!/bin/sh\nexec %s --no-sandbox "$@"\n' "$CLOUD_CHROME" > "$CACHE/chrome"
    chmod +x "$CACHE/chrome"
    export CHROME_PATH="$CACHE/chrome"
  else
    export CHROME_PATH="$CLOUD_CHROME"
  fi
fi
exec node "$ROOT/.claude/skills/hallmark/scripts/sloplint.mjs" "$@" --render

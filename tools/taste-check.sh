#!/usr/bin/env bash
# Browser-Check vom Taste-Skill, auch in Claude-Cloud-Sessions.
# Aufruf im Ordner der Website: tools/taste-check.sh index.html --kind place   (weitere Optionen: --full)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/taste-check"
# Chromium verweigert den Start als root ohne --no-sandbox. Nur in diesem Fall abschalten.
CLOUD_CHROME=/opt/pw-browsers/chromium
if [ -z "${CHROME_PATH:-}" ] && [ -x "$CLOUD_CHROME" ]; then
  if [ "$(id -u)" = 0 ]; then
    mkdir -p "$CACHE"
    printf '#!/bin/sh\nexec %s --no-sandbox "$@"\n' "$CLOUD_CHROME" > "$CACHE/chrome"
    chmod +x "$CACHE/chrome"
    export CHROME_PATH="$CACHE/chrome"
  else
    export CHROME_PATH="$CLOUD_CHROME"
  fi
fi
exec node "$ROOT/.claude/skills/design-taste-frontend/scripts/look.mjs" "$@"

#!/usr/bin/env bash
set -euo pipefail
APP="${1:-leora-finder}"
BASE_URL="${LEORA_BASE_URL:-https://github.com/Linesi1989/LeoraOS-Web/releases/download/v1.0.0-flowers-gate}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "→ Instalando LeoraOS Runtime + ${APP}…"
for p in leora-runtime "$APP"; do
  curl -fsSL "${BASE_URL}/${p}_1.0.0_all.deb" -o "$TMP/${p}.deb"
done
sudo apt update && sudo apt install -y "$TMP/leora-runtime.deb" "$TMP/${APP}.deb"
echo "✓ ${APP} instalado correctamente."

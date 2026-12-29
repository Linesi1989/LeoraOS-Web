#!/usr/bin/env bash
set -euo pipefail
REPO_URL="${1:-${LEORA_APT_URL:-}}"
if [[ -z "$REPO_URL" ]]; then
  echo "Uso: curl -fsSL https://TU-WEB/apt/setup-leora-apt.sh | sudo bash -s -- https://TU-WEB/apt"
  exit 1
fi
REPO_URL="${REPO_URL%/}"
echo "→ Añadiendo repositorio oficial APT de LeoraOS ($REPO_URL)…"
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "$REPO_URL/leoraos-archive-keyring.gpg" | sudo tee /etc/apt/keyrings/leoraos.gpg >/dev/null
sudo chmod 0644 /etc/apt/keyrings/leoraos.gpg
echo "deb [signed-by=/etc/apt/keyrings/leoraos.gpg] $REPO_URL stable main" | sudo tee /etc/apt/sources.list.d/leoraos.list >/dev/null
sudo apt update
echo "✓ Repositorio LeoraOS listo. Instala cualquier app, por ejemplo:"
echo "  sudo apt install leora-music leora-tv leora-finder leora-spotlight leora-mobile-hub"

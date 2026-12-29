#!/usr/bin/env bash
set -euo pipefail

# Orquestador unificado para publicar las 19 apps de LeoraOS en las tiendas de Linux
# usando GitHub (Linesi1989/LeoraOS-Web) como fuente única de verdad.
#
# Uso:
#   GH_TOKEN='TU_TOKEN_GHP' bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh github
#   bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh aur
#   bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh snap
#   bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh flathub

WEB_SRC="/home/leonardo/LeoraOS-Web"
WEB_REPO="/home/leonardo/LeoraOS-Publish/repos/LeoraOS-Web"
SSH_KEY="/home/leonardo/.ssh/id_ed25519_leoraos"
GH_OWNER="Linesi1989"
GH_REPO="LeoraOS-Web"
TAG="v1.0.0-flowers-gate"
MODE="${1:-help}"

start_ssh() {
    eval "$(ssh-agent -s)" >/dev/null
    ssh-add "$SSH_KEY" >/dev/null
}

publish_github() {
    if [[ -z "${GH_TOKEN:-}" ]]; then
        echo "ERROR: Necesitas GH_TOKEN (Classic PAT ghp_... con scope 'repo') para subir los 19 .deb a GitHub Releases."
        exit 1
    fi
    start_ssh

    echo "==> [1/3] Sincronizando site/, apt/, stores/ y GitHub Pages workflow en $WEB_REPO..."
    mkdir -p "$WEB_REPO/.github/workflows" "$WEB_REPO/site/downloads"
    cp -a "$WEB_SRC/.github/workflows/deploy-pages.yml" "$WEB_REPO/.github/workflows/"
    rm -rf "$WEB_REPO/site/apt" "$WEB_REPO/stores"
    cp -a "$WEB_SRC/site/apt" "$WEB_REPO/site/apt"
    cp -a "$WEB_SRC/stores" "$WEB_REPO/stores"
    cp -a "$WEB_SRC/scripts" "$WEB_REPO/"
    for f in manifest.json SHA256SUMS.txt install-leora-app.sh; do
        [[ -f "$WEB_SRC/site/downloads/$f" ]] && cp -a "$WEB_SRC/site/downloads/$f" "$WEB_REPO/site/downloads/$f"
    done

    git -C "$WEB_REPO" add -A
    if ! git -C "$WEB_REPO" diff --cached --quiet; then
        git -C "$WEB_REPO" commit -S -m "release(stores): 19 paquetes .deb, repo APT GPG y manifiestos Flathub/AUR/Snap"
    fi
    git -C "$WEB_REPO" push origin main --tags

    echo "==> [2/3] Creando o consultando GitHub Release $TAG en $GH_OWNER/$GH_REPO..."
    rel_json=$(curl -sS -H "Authorization: Bearer ${GH_TOKEN}" -H "Accept: application/vnd.github+json" \
        "https://api.github.com/repos/${GH_OWNER}/${GH_REPO}/releases/tags/${TAG}")
    rel_id=$(python3 -c 'import json,sys; d=json.loads(sys.argv[1]); print(d.get("id",""))' "$rel_json")
    if [[ -z "$rel_id" ]]; then
        rel_json=$(curl -sS -X POST -H "Authorization: Bearer ${GH_TOKEN}" -H "Accept: application/vnd.github+json" \
            "https://api.github.com/repos/${GH_OWNER}/${GH_REPO}/releases" \
            -d "{\"tag_name\":\"${TAG}\",\"name\":\"LeoraOS 1 Flowers Gate — 19 Paquetes Linux (.deb)\",\"body\":\"Paquetes .deb oficiales de las 18 apps de LeoraOS + leora-runtime + repositorio APT firmado GPG.\",\"draft\":false,\"prerelease\":false}")
        rel_id=$(python3 -c 'import json,sys; d=json.loads(sys.argv[1]); print(d.get("id",""))' "$rel_json")
    fi
    if [[ -z "$rel_id" ]]; then
        echo "ERROR al obtener/crear el Release: $rel_json"
        exit 1
    fi
    echo "   Release ID: $rel_id"

    echo "==> [3/3] Subiendo los 19 .deb + SHA256SUMS.txt a GitHub Releases..."
    existing_assets=$(curl -sS -H "Authorization: Bearer ${GH_TOKEN}" -H "Accept: application/vnd.github+json" \
        "https://api.github.com/repos/${GH_OWNER}/${GH_REPO}/releases/${rel_id}/assets?per_page=100")

    for asset in "$WEB_SRC"/site/downloads/*.deb "$WEB_SRC"/site/downloads/SHA256SUMS.txt; do
        fname=$(basename "$asset")
        old_id=$(python3 -c 'import json,sys; arr=json.loads(sys.argv[1]); n=sys.argv[2]; print(next((str(a["id"]) for a in arr if isinstance(a,dict) and a.get("name")==n),""))' "$existing_assets" "$fname")
        if [[ -n "$old_id" ]]; then
            curl -sS -X DELETE -H "Authorization: Bearer ${GH_TOKEN}" -H "Accept: application/vnd.github+json" \
                "https://api.github.com/repos/${GH_OWNER}/${GH_REPO}/releases/assets/${old_id}" >/dev/null
        fi
        code=$(curl -sS -o /dev/null -w "%{http_code}" -X POST \
            -H "Authorization: Bearer ${GH_TOKEN}" \
            -H "Content-Type: application/octet-stream" \
            --data-binary "@${asset}" \
            "https://uploads.github.com/repos/${GH_OWNER}/${GH_REPO}/releases/${rel_id}/assets?name=${fname}")
        echo "   [HTTP $code] $fname"
    done

    echo ""
    echo "==> LISTO EN GITHUB:"
    echo "    • Releases (19 .deb): https://github.com/${GH_OWNER}/${GH_REPO}/releases/tag/${TAG}"
    echo "    • Activa GitHub Pages una sola vez en: https://github.com/${GH_OWNER}/${GH_REPO}/settings/pages"
    echo "      (Source -> GitHub Actions) y tu repo APT quedará activo en:"
    echo "      https://linesi1989.github.io/LeoraOS-Web/apt"
}

publish_aur() {
    start_ssh
    local work="/tmp/leora-aur-push"
    rm -rf "$work"
    mkdir -p "$work"
    # Publicar primero leora-runtime-bin y luego las 18 apps
    local pkgs=("leora-runtime-bin")
    for d in "$WEB_SRC"/stores/aur/*; do
        local name
        name=$(basename "$d")
        [[ "$name" == "leora-runtime-bin" ]] && continue
        pkgs+=("$name")
    done
    for pkg in "${pkgs[@]}"; do
        echo "==> Publicando AUR: $pkg..."
        local dst="$work/$pkg"
        git clone "ssh://aur@aur.archlinux.org/${pkg}.git" "$dst"
        cp "$WEB_SRC/stores/aur/$pkg/PKGBUILD" "$WEB_SRC/stores/aur/$pkg/.SRCINFO" "$dst/"
        git -C "$dst" add PKGBUILD .SRCINFO
        if ! git -C "$dst" diff --cached --quiet; then
            git -C "$dst" commit -m "Release $pkg 1.0.0-1 (LeoraOS 1 Flowers Gate)"
            git -C "$dst" push origin master
        else
            echo "   Sin cambios en $pkg."
        fi
    done
    echo "==> TODOS LOS 19 PAQUETES SUBIDOS A AUR."
}

publish_snap() {
    command -v snapcraft >/dev/null || { echo "ERROR: instala snapcraft primero (sudo snap install snapcraft --classic)."; exit 1; }
    for d in "$WEB_SRC"/stores/snap/*; do
        local pkg
        pkg=$(basename "$d")
        echo "==> Construyendo y subiendo Snap: $pkg..."
        (
            cd "$d"
            snapcraft register "$pkg" || true
            snapcraft
            snapcraft upload --release=stable "${pkg}"_*.snap
        )
    done
    echo "==> TODOS LOS 18 SNAPS SUBIDOS A SNAP STORE."
}

publish_flathub() {
    start_ssh
    local fork_dir="/tmp/flathub-fork"
    echo "==> Preparando ramas Flathub desde tu fork git@github.com:${GH_OWNER}/flathub.git..."
    echo "    (Asegúrate de haber hecho fork de https://github.com/flathub/flathub primero)."
    rm -rf "$fork_dir"
    git clone --branch new-pr "git@github.com:${GH_OWNER}/flathub.git" "$fork_dir"
    for d in "$WEB_SRC"/stores/flathub/*; do
        local app_id
        app_id=$(basename "$d")
        echo "==> Rama Flathub: $app_id..."
        git -C "$fork_dir" checkout -B "$app_id" origin/new-pr
        mkdir -p "$fork_dir/$app_id"
        cp "$d/"* "$fork_dir/$app_id/"
        git -C "$fork_dir" add "$app_id"
        git -C "$fork_dir" commit -S -m "Add $app_id"
        git -C "$fork_dir" push -u origin "$app_id"
        echo "   Abre el PR aquí: https://github.com/flathub/flathub/compare/new-pr...${GH_OWNER}:flathub:${app_id}?expand=1"
    done
    echo "==> TODAS LAS 18 RAMAS FLATHUB SUBIDAS A TU FORK."
}

case "$MODE" in
    github)  publish_github ;;
    aur)     publish_aur ;;
    snap)    publish_snap ;;
    flathub) publish_flathub ;;
    *)
        echo "Uso: bash $0 {github|aur|snap|flathub}"
        echo "  github  -> Publica repo APT en GitHub Pages + sube los 19 .deb a GitHub Releases"
        echo "  aur     -> Sube los 19 paquetes a AUR (Arch/Manjaro/CachyOS)"
        echo "  snap    -> Compila y sube los 18 snaps a Snap Store (Ubuntu Software)"
        echo "  flathub -> Sube las 18 ramas io.github.linesi1989.* a tu fork de Flathub"
        ;;
esac

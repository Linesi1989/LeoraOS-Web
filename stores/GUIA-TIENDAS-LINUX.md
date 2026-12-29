# Publicación Unificada en Tiendas de Linux — 19 Paquetes (`github.com/Linesi1989`)

Todos los paquetes descargan desde **GitHub Releases** (`https://github.com/Linesi1989/LeoraOS-Web/releases/download/v1.0.0-flowers-gate/`) y el repositorio APT vive gratis en **GitHub Pages** (`https://linesi1989.github.io/LeoraOS-Web/apt`).

## 1. GitHub Releases + GitHub Pages (APT oficial — Ubuntu/Debian/Mint/Pop!_OS)
```bash
GH_TOKEN='TU_TOKEN_GHP' bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh github
```
Activa GitHub Pages (`Settings → Pages → Source: GitHub Actions`) en `github.com/Linesi1989/LeoraOS-Web`.
Cualquier usuario instalará tus 18 apps con:
```bash
curl -fsSL https://linesi1989.github.io/LeoraOS-Web/apt/setup-leora-apt.sh | sudo bash -s -- https://linesi1989.github.io/LeoraOS-Web/apt
sudo apt install leora-finder leora-music leora-tv leora-maps leora-chess leora-cards
```

## 2. AUR (Arch / Manjaro / CachyOS / EndeavourOS — 19 paquetes en lote)
1. Crea cuenta gratis en https://aur.archlinux.org/register y pega tu clave `/home/leonardo/.ssh/id_ed25519_leoraos.pub`.
2. Ejecuta:
```bash
bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh aur
```

## 3. Snap Store (Ubuntu Software — 18 snaps en lote)
1. Crea cuenta gratis en https://snapcraft.io y ejecuta `snapcraft login`.
2. Ejecuta:
```bash
bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh snap
```

## 4. Flathub (KDE Discover / GNOME Software / Fedora / SteamOS — 18 apps `io.github.linesi1989.*`)
Los 18 manifiestos usan `io.github.linesi1989.<App>` para verificación automática y gratuita con tu cuenta de GitHub.
```bash
bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh flathub
```

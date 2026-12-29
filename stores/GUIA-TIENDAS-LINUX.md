# Guía de Publicación en Tiendas de Linux (Fase 1 · 0 €/mes)

## 1. Repositorio APT oficial (Ubuntu, Debian, Linux Mint, Pop!_OS)
Ya se genera automáticamente dentro de `site/apt/` con firma GPG real (`InRelease`, `Release.gpg`, `leoraos-archive-keyring.gpg`).
Cuando subas `site/` a Cloudflare Pages o GitHub Pages, cualquier usuario podrá instalar tus apps con:
```bash
curl -fsSL https://TU-DOMINIO/apt/setup-leora-apt.sh | sudo bash -s -- https://TU-DOMINIO/apt
sudo apt install leora-music leora-tv leora-finder leora-spotlight leora-mobile-hub
```

## 2. Flathub (KDE Discover, GNOME Software, SteamOS, Fedora)
En `stores/flathub/<app-id>/` tienes cada `.yml` y su `.metainfo.xml` con licencia SPDX y metadatos AppStream.
1. Haz fork de `https://github.com/flathub/flathub` (rama `new-pr`).
2. Copia el directorio `stores/flathub/io.leoraos.Music/` (por ejemplo) en tu PR hacia Flathub.
3. El bot de Flathub compila y publica gratis la ficha en KDE Discover y GNOME Software.

## 3. AUR (Arch Linux, Manjaro, EndeavourOS, CachyOS)
En `stores/aur/<pkg>-bin/` tienes los `PKGBUILD` listos con SHA-256 reales.
1. Publica primero `leora-runtime-bin` en `ssh://aur@aur.archlinux.org/leora-runtime-bin.git`.
2. Después sube cada app (`leora-music-bin`, `leora-finder-bin`, etc.) ejecutando `makepkg --printsrcinfo > .SRCINFO && git push`.

## 4. Snap Store (Ubuntu Software)
En `stores/snap/<pkg>/snapcraft.yaml` tienes la receta base. Con una cuenta gratuita en `snapcraft.io`:
```bash
snapcraft && snapcraft upload --release=stable *.snap
```

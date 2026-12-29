#!/usr/bin/env python3
"""Generate Linux store manifests (Flathub/AppStream, AUR PKGBUILD, Snapcraft) for all LeoraOS apps."""
from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
STORES = ROOT / "stores"
MANIFEST_JSON = ROOT / "site" / "downloads" / "manifest.json"
VERSION = "1.0.0"
RELEASE_DATE = "2026-12-26"

STORE_APPS = [
    {
        "pkg": "leora-finder",
        "app_id": "io.leoraos.Finder",
        "name": "LeoraFinder",
        "summary": "Liquid Glass file manager with Cover Flow, Miller columns, Quick Look, and always-on-top dialogs",
        "desc": "LeoraFinder brings a refined Liquid Glass browsing experience to Linux with Miller columns, Cover Flow, instant Quick Look preview, multi-cloud rclone mounting, and Rust-powered disk analysis.",
        "cat": "System;FileManager;",
        "cmd": "leora-finder",
        "keywords": ["files", "finder", "coverflow", "liquid glass", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland", "--filesystem=home"],
    },
    {
        "pkg": "leora-tv",
        "app_id": "io.leoraos.TV",
        "name": "LeoraTV",
        "summary": "Cinema hub with live TV, series resume, Chromecast casting, and offline downloads",
        "desc": "LeoraTV offers a full-bleed cinema interface with live IPTV channels, series progress tracking, native Chromecast/Google TV remote control, and CPU-light offline downloads.",
        "cat": "AudioVideo;Video;",
        "cmd": "leora-tv",
        "keywords": ["tv", "video", "chromecast", "offline", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland", "--socket=pulseaudio", "--share=network", "--device=dri"],
    },
    {
        "pkg": "leora-music",
        "app_id": "io.leoraos.Music",
        "name": "Leora Music",
        "summary": "Liquid Glass music player with synced offline .lrc lyrics, crossfade, and live Cast remote controls",
        "desc": "Leora Music combines local library playback, live radio, offline download queue, cached synced .lrc lyrics, smooth crossfade transitions, and full remote control while casting to Chromecast or Google Nest.",
        "cat": "AudioVideo;Audio;",
        "cmd": "leora-music",
        "keywords": ["music", "lyrics", "chromecast", "crossfade", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland", "--socket=pulseaudio", "--share=network", "--filesystem=xdg-music"],
    },
    {
        "pkg": "leora-spotlight",
        "app_id": "io.leoraos.Spotlight",
        "name": "Leora Spotlight",
        "summary": "Multi-monitor quick launcher for apps, files, notes, calculator, and system actions",
        "desc": "Leora Spotlight opens directly on the screen under your cursor to search applications, local files, calculations, notes, and LeoraOS actions in milliseconds.",
        "cat": "Utility;",
        "cmd": "leora-spotlight",
        "keywords": ["launcher", "spotlight", "search", "productivity", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland", "--filesystem=home:ro"],
    },
    {
        "pkg": "leora-brisadock",
        "app_id": "io.leoraos.BrisaDock",
        "name": "BrisaDock",
        "summary": "Multi-monitor Liquid Glass dock with smooth magnification, folder stacks, and Applications drawer",
        "desc": "BrisaDock is a floating multi-monitor desktop dock featuring Liquid Glass styling, smooth zoom magnification, interactive folder stacks, and a cursor-aware Applications launcher.",
        "cat": "System;",
        "cmd": "brisadock-leora",
        "keywords": ["dock", "launcher", "panel", "liquid glass", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland"],
    },
    {
        "pkg": "leora-aitana",
        "app_id": "io.leoraos.Aitana",
        "name": "Aitana AI",
        "summary": "Local-first voice assistant with offline Ollama fallback, call interpreter, and Second Brain",
        "desc": "Aitana AI runs local-first voice and text assistance with circuit-breaker FreeLLM routing, offline Ollama fallback, Cicada live call notes without cloud bots, and semantic Second Brain search.",
        "cat": "Utility;",
        "cmd": "leora-aitana",
        "keywords": ["ai", "voice", "assistant", "ollama", "offline", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland", "--socket=pulseaudio", "--share=network"],
    },
    {
        "pkg": "leora-shorts-studio",
        "app_id": "io.leoraos.ShortsStudio",
        "name": "ShortsStudio",
        "summary": "Free local factory for 9:16 Shorts and 16:9 long-form videos with karaoke captions",
        "desc": "ShortsStudio creates broadcast-loudness vertical Shorts and 16:9 widescreen videos offline using local neural TTS, word-level Whisper karaoke subtitles, editorial cards, and YouTube Data API v3 upload.",
        "cat": "AudioVideo;",
        "cmd": "shorts-studio",
        "keywords": ["video", "shorts", "youtube", "whisper", "ffmpeg", "leoraos"],
        "flatpak_perms": ["--share=network", "--filesystem=home"],
    },
    {
        "pkg": "leora-mobile-hub",
        "app_id": "io.leoraos.MobileHub",
        "name": "Leora Mobile Ecosystem",
        "summary": "LAN Continuity bridge connecting Android phones and tablets with LeoraPC",
        "desc": "Connect Android phones and tablets to your Linux PC over local Wi-Fi with Universal Clipboard, LeoraDrop Express file sharing, Handoff link opening, media remote controls, and Flowers Gate mobile customization.",
        "cat": "Network;Utility;",
        "cmd": "leora-mobile-hub",
        "keywords": ["android", "continuity", "airdrop", "clipboard", "tablet", "leoraos"],
        "flatpak_perms": ["--share=ipc", "--socket=fallback-x11", "--socket=wayland", "--share=network", "--filesystem=xdg-download"],
    },
]


def _write_metainfo(app: dict, out_dir: Path) -> None:
    kw_xml = "\n    ".join(f"<keyword>{escape(k)}</keyword>" for k in app["keywords"])
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>{app['app_id']}</id>
  <name>{escape(app['name'])}</name>
  <summary>{escape(app['summary'])}</summary>
  <metadata_license>CC0-1.0</metadata_license>
  <project_license>GPL-3.0-or-later</project_license>
  <developer id="io.leoraos">
    <name>Hollman Leonardo (LeoraOS)</name>
  </developer>
  <description>
    <p>{escape(app['desc'])}</p>
  </description>
  <launchable type="desktop-id">{app['pkg']}.desktop</launchable>
  <url type="homepage">https://leoraos.pages.dev</url>
  <content_rating type="oars-1.1" />
  <keywords>
    {kw_xml}
  </keywords>
  <releases>
    <release version="{VERSION}" date="{RELEASE_DATE}">
      <description>
        <p>Initial public release of {escape(app['name'])} from LeoraOS 1 Flowers Gate LTS.</p>
      </description>
    </release>
  </releases>
</component>
"""
    (out_dir / f"{app['app_id']}.metainfo.xml").write_text(xml, encoding="utf-8")


def _write_flatpak(app: dict, out_dir: Path, sha: str) -> None:
    perms = "\n  ".join(f"- {p}" for p in app["flatpak_perms"])
    yml = f"""app-id: {app['app_id']}
runtime: org.kde.Platform
runtime-version: '5.15-23.08'
sdk: org.kde.Sdk
command: {app['cmd']}
finish-args:
  {perms}
modules:
  - name: {app['pkg']}
    buildsystem: simple
    build-commands:
      - ar x {app['pkg']}_{VERSION}_all.deb
      - tar -xf data.tar.* -C /app --strip-components=1
      - install -Dm644 {app['app_id']}.metainfo.xml /app/share/metainfo/{app['app_id']}.metainfo.xml
    sources:
      - type: file
        url: https://leoraos.pages.dev/downloads/{app['pkg']}_{VERSION}_all.deb
        sha256: {sha}
      - type: file
        path: {app['app_id']}.metainfo.xml
"""
    (out_dir / f"{app['app_id']}.yml").write_text(yml, encoding="utf-8")


def _write_aur(app: dict, out_dir: Path, sha: str, rt_sha: str) -> None:
    needs_rt = app["pkg"] not in ("leora-brisadock", "leora-shorts-studio")
    deps = "('python' 'python-pyqt5' 'ffmpeg' 'leora-runtime-bin')" if needs_rt else "('python' 'ffmpeg')"
    pkgbuild = f"""# Maintainer: Hollman Leonardo <release@leoraos.org>
pkgname={app['pkg']}-bin
pkgver={VERSION}
pkgrel=1
pkgdesc="{app['summary']}"
arch=('any')
url="https://leoraos.pages.dev"
license=('GPL-3.0-or-later')
depends={deps}
source=("https://leoraos.pages.dev/downloads/{app['pkg']}_${{pkgver}}_all.deb")
sha256sums=('{sha}')

package() {{
  bsdtar -xf "${{srcdir}}/data.tar."* -C "${{pkgdir}}/"
}}
"""
    (out_dir / "PKGBUILD").write_text(pkgbuild, encoding="utf-8")


def _write_snap(app: dict, out_dir: Path) -> None:
    snap = f"""name: {app['pkg']}
base: core22
version: '{VERSION}'
summary: {app['summary'][:78]}
description: |
  {app['desc']}
grade: stable
confinement: strict

apps:
  {app['pkg']}:
    command: usr/local/bin/{app['cmd']}
    plugs: [desktop, desktop-legacy, wayland, x11, network, audio-playback, home]

parts:
  {app['pkg']}:
    plugin: dump
    source: ../../site/downloads/{app['pkg']}_{VERSION}_all.deb
    source-type: deb
"""
    (out_dir / "snapcraft.yaml").write_text(snap, encoding="utf-8")


def main() -> int:
    data = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    by_pkg = {p["pkg"]: p["sha256"] for p in data.get("packages", [])}
    rt_sha = by_pkg.get("leora-runtime", "")

    # Also emit AUR PKGBUILD for leora-runtime-bin
    rt_dir = STORES / "aur" / "leora-runtime-bin"
    rt_dir.mkdir(parents=True, exist_ok=True)
    (rt_dir / "PKGBUILD").write_text(
        f"""# Maintainer: Hollman Leonardo <release@leoraos.org>
pkgname=leora-runtime-bin
pkgver={VERSION}
pkgrel=1
pkgdesc="Shared Liquid Glass UI runtime, LeoCast, offline download manager, and LeoraFix CLI"
arch=('any')
url="https://leoraos.pages.dev"
license=('GPL-3.0-or-later')
depends=('python' 'python-pyqt5' 'python-pillow' 'ffmpeg')
source=("https://leoraos.pages.dev/downloads/leora-runtime_${{pkgver}}_all.deb")
sha256sums=('{rt_sha}')

package() {{
  bsdtar -xf "${{srcdir}}/data.tar."* -C "${{pkgdir}}/"
}}
""",
        encoding="utf-8",
    )

    for app in STORE_APPS:
        sha = by_pkg.get(app["pkg"], "0" * 64)
        fp_dir = STORES / "flathub" / app["app_id"]
        fp_dir.mkdir(parents=True, exist_ok=True)
        _write_metainfo(app, fp_dir)
        _write_flatpak(app, fp_dir, sha)

        aur_dir = STORES / "aur" / f"{app['pkg']}-bin"
        aur_dir.mkdir(parents=True, exist_ok=True)
        _write_aur(app, aur_dir, sha, rt_sha)

        snap_dir = STORES / "snap" / app["pkg"]
        snap_dir.mkdir(parents=True, exist_ok=True)
        _write_snap(app, snap_dir)

    guide = STORES / "GUIA-TIENDAS-LINUX.md"
    guide.write_text(
        """# Guía de Publicación en Tiendas de Linux (Fase 1 · 0 €/mes)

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
""",
        encoding="utf-8",
    )
    print(f"LINUX_STORES_GENERATED_OK: {len(STORE_APPS)} Flathub + {len(STORE_APPS)+1} AUR + {len(STORE_APPS)} Snap -> {STORES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

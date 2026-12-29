#!/usr/bin/env python3
"""Generate Linux store manifests (Flathub io.github.linesi1989.*, AUR PKGBUILD, Snapcraft) for all 18 apps."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
STORES = ROOT / "stores"
MANIFEST_JSON = ROOT / "site" / "downloads" / "manifest.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from store_catalog import (  # noqa: E402
    GH_USER,
    GH_USER_LOWER,
    PAGES_URL,
    RELEASE_DATE,
    RELEASES_BASE,
    STORE_APPS,
    VERSION,
)


def _write_metainfo(app: dict, out_dir: Path) -> None:
    kw_xml = "\n    ".join(f"<keyword>{escape(k)}</keyword>" for k in app["keywords"])
    lic = app.get("license", "GPL-3.0-or-later")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>{app['app_id']}</id>
  <name>{escape(app['name'])}</name>
  <summary>{escape(app['summary'])}</summary>
  <metadata_license>CC0-1.0</metadata_license>
  <project_license>{lic}</project_license>
  <developer id="io.github.{GH_USER_LOWER}">
    <name>Hollman Leonardo Ballen Atencia (LeoraOS)</name>
  </developer>
  <description>
    <p>{escape(app['desc'])}</p>
  </description>
  <launchable type="desktop-id">{app['pkg']}.desktop</launchable>
  <url type="homepage">{PAGES_URL}</url>
  <url type="vcs-browser">https://github.com/{GH_USER}</url>
  <content_rating type="oars-1.1" />
  <keywords>
    {kw_xml}
  </keywords>
  <releases>
    <release version="{VERSION}" date="{RELEASE_DATE}">
      <description>
        <p>Official release v{VERSION} of {escape(app['name'])} (LeoraOS 1 Flowers Gate LTS).</p>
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
        url: {RELEASES_BASE}/{app['pkg']}_{VERSION}_all.deb
        sha256: {sha}
      - type: file
        path: {app['app_id']}.metainfo.xml
"""
    (out_dir / f"{app['app_id']}.yml").write_text(yml, encoding="utf-8")


def _write_srcinfo(out_dir: Path, *, pkgname: str, pkgdesc: str, lic: str, deps: list[str], deb_url: str, sha: str) -> None:
    dep_lines = "\n".join(f"\tdepends = {d}" for d in deps)
    srcinfo = f"""pkgbase = {pkgname}
\tpkgdesc = {pkgdesc}
\tpkgver = {VERSION}
\tpkgrel = 1
\turl = {PAGES_URL}
\tarch = any
\tlicense = {lic}
{dep_lines}
\tsource = {deb_url}
\tsha256sums = {sha}

pkgname = {pkgname}
"""
    (out_dir / ".SRCINFO").write_text(srcinfo, encoding="utf-8")


def _write_aur(app: dict, out_dir: Path, sha: str) -> None:
    needs_rt = app["pkg"] not in ("leora-brisadock", "leora-shorts-studio")
    webkit_apps = {"leora-maps", "leora-chess", "leora-arcade"}
    if app["pkg"] in webkit_apps:
        dep_list = ["python", "python-gobject", "webkit2gtk-4.1", "leora-runtime-bin"]
    elif needs_rt:
        dep_list = ["python", "python-pyqt5", "ffmpeg", "leora-runtime-bin"]
    else:
        dep_list = ["python", "ffmpeg"]
    deps = "(" + " ".join(f"'{d}'" for d in dep_list) + ")"
    lic = app.get("license", "GPL-3.0-or-later")
    deb_url = f"{RELEASES_BASE}/{app['pkg']}_{VERSION}_all.deb"
    pkgbuild = f"""# Maintainer: Hollman Leonardo Ballen Atencia <linesielorigina@gmail.com>
pkgname={app['pkg']}-bin
pkgver={VERSION}
pkgrel=1
pkgdesc="{app['summary']}"
arch=('any')
url="{PAGES_URL}"
license=('{lic}')
depends={deps}
source=("{RELEASES_BASE}/{app['pkg']}_${{pkgver}}_all.deb")
sha256sums=('{sha}')

package() {{
  bsdtar -xf "${{srcdir}}/data.tar."* -C "${{pkgdir}}/"
}}
"""
    (out_dir / "PKGBUILD").write_text(pkgbuild, encoding="utf-8")
    _write_srcinfo(out_dir, pkgname=f"{app['pkg']}-bin", pkgdesc=app["summary"], lic=lic, deps=dep_list, deb_url=deb_url, sha=sha)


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

    # Clean stale old-domain manifests (e.g. io.leoraos.*)
    for sub in ("flathub", "aur", "snap"):
        p = STORES / sub
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True, exist_ok=True)

    # AUR leora-runtime-bin
    rt_dir = STORES / "aur" / "leora-runtime-bin"
    rt_dir.mkdir(parents=True, exist_ok=True)
    (rt_dir / "PKGBUILD").write_text(
        f"""# Maintainer: Hollman Leonardo Ballen Atencia <linesielorigina@gmail.com>
pkgname=leora-runtime-bin
pkgver={VERSION}
pkgrel=1
pkgdesc="Shared Liquid Glass UI runtime, LeoCast, offline download manager, and LeoraFix CLI"
arch=('any')
url="{PAGES_URL}"
license=('GPL-3.0-or-later')
depends=('python' 'python-pyqt5' 'python-pillow' 'ffmpeg')
source=("{RELEASES_BASE}/leora-runtime_${{pkgver}}_all.deb")
sha256sums=('{rt_sha}')

package() {{
  bsdtar -xf "${{srcdir}}/data.tar."* -C "${{pkgdir}}/"
}}
""",
        encoding="utf-8",
    )
    _write_srcinfo(
        rt_dir,
        pkgname="leora-runtime-bin",
        pkgdesc="Shared Liquid Glass UI runtime, LeoCast, offline download manager, and LeoraFix CLI",
        lic="GPL-3.0-or-later",
        deps=["python", "python-pyqt5", "python-pillow", "ffmpeg"],
        deb_url=f"{RELEASES_BASE}/leora-runtime_{VERSION}_all.deb",
        sha=rt_sha,
    )

    for app in STORE_APPS:
        sha = by_pkg[app["pkg"]]
        fp_dir = STORES / "flathub" / app["app_id"]
        fp_dir.mkdir(parents=True, exist_ok=True)
        _write_metainfo(app, fp_dir)
        _write_flatpak(app, fp_dir, sha)

        aur_dir = STORES / "aur" / f"{app['pkg']}-bin"
        aur_dir.mkdir(parents=True, exist_ok=True)
        _write_aur(app, aur_dir, sha)

        snap_dir = STORES / "snap" / app["pkg"]
        snap_dir.mkdir(parents=True, exist_ok=True)
        _write_snap(app, snap_dir)

    guide = STORES / "GUIA-TIENDAS-LINUX.md"
    guide.write_text(
        f"""# Publicación Unificada en Tiendas de Linux — 19 Paquetes (`github.com/{GH_USER}`)

Todos los paquetes descargan desde **GitHub Releases** (`{RELEASES_BASE}/`) y el repositorio APT vive gratis en **GitHub Pages** (`{PAGES_URL}/apt`).

## 1. GitHub Releases + GitHub Pages (APT oficial — Ubuntu/Debian/Mint/Pop!_OS)
```bash
GH_TOKEN='TU_TOKEN_GHP' bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh github
```
Activa GitHub Pages (`Settings → Pages → Source: GitHub Actions`) en `github.com/{GH_USER}/LeoraOS-Web`.
Cualquier usuario instalará tus 18 apps con:
```bash
curl -fsSL {PAGES_URL}/apt/setup-leora-apt.sh | sudo bash -s -- {PAGES_URL}/apt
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

## 4. Flathub (KDE Discover / GNOME Software / Fedora / SteamOS — 18 apps `io.github.{GH_USER_LOWER}.*`)
Los 18 manifiestos usan `io.github.{GH_USER_LOWER}.<App>` para verificación automática y gratuita con tu cuenta de GitHub.
```bash
bash /home/leonardo/LeoraOS-Web/scripts/publish_linux_stores.sh flathub
```
""",
        encoding="utf-8",
    )
    print(f"LINUX_STORES_GENERATED_OK: {len(STORE_APPS)} Flathub + {len(STORE_APPS)+1} AUR + {len(STORE_APPS)} Snap -> {STORES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

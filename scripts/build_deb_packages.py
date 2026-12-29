#!/usr/bin/env python3
"""Build clean, multi-user, standalone .deb packages for individual LeoraOS native apps.

Strips __pycache__, .pyc, personal configs, tokens, and user paths so every .deb installs
cleanly into /opt/leoraos/ + /usr/local/bin/ + /usr/share/applications/ on any Debian/Ubuntu/Mint PC.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "downloads"
HOME = Path.home()
LEO_SHARE = HOME / ".local/share/leoos"
VERSION = "1.0.0"

IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "*.pyc", "*.pyo", ".git", ".venv", "venv",
    "output", "_build", "cache", "perfiles", "*.log",
    "client_secret*.json", "*.secret", "secrets.json", ".env", ".env.*",
    "*_token.json", "token.json", "youtube_token.json",
)

PACKAGES = [
    {
        "pkg": "leora-runtime",
        "title": "LeoraOS Core Runtime",
        "deps": "python3, python3-pyqt5, python3-pil, ffmpeg",
        "desc": "Bibliotecas Liquid Glass (leora_ui, ui_v6), LeoCast, gestor offline compartido, LeoraFix y CLI leora-ctl.",
        "files": [
            (LEO_SHARE / "macos_ui.py", "opt/leoraos/share/macos_ui.py"),
            (LEO_SHARE / "media_download_manager.py", "opt/leoraos/share/media_download_manager.py"),
            (LEO_SHARE / "mpv_engine.py", "opt/leoraos/share/mpv_engine.py"),
            (LEO_SHARE / "vlc_engine.py", "opt/leoraos/share/vlc_engine.py"),
            (LEO_SHARE / "leo_cast.py", "opt/leoraos/share/leo_cast.py"),
            (LEO_SHARE / "leo_cast_rc.py", "opt/leoraos/share/leo_cast_rc.py"),
            (LEO_SHARE / "leo_cast_v2.py", "opt/leoraos/share/leo_cast_v2.py"),
            (LEO_SHARE / "mpris_bridge.py", "opt/leoraos/share/mpris_bridge.py"),
            (LEO_SHARE / "appearance.py", "opt/leoraos/share/appearance.py"),
            (LEO_SHARE / "sound_control.py", "opt/leoraos/share/sound_control.py"),
            (LEO_SHARE / "radial_converter.py", "opt/leoraos/share/radial_converter.py"),
            (LEO_SHARE / "notes_store.py", "opt/leoraos/share/notes_store.py"),
            (LEO_SHARE / "alerts_engine.py", "opt/leoraos/share/alerts_engine.py"),
            (LEO_SHARE / "ai_engines_bridge.py", "opt/leoraos/share/ai_engines_bridge.py"),
            (LEO_SHARE / "leo_asr.py", "opt/leoraos/share/leo_asr.py"),
            (LEO_SHARE / "autoglm_android.py", "opt/leoraos/share/autoglm_android.py"),
            (LEO_SHARE / "browserskill_bridge.py", "opt/leoraos/share/browserskill_bridge.py"),
            (LEO_SHARE / "autoclip_engine.py", "opt/leoraos/share/autoclip_engine.py"),
            (LEO_SHARE / "geo_sleuth_engine.py", "opt/leoraos/share/geo_sleuth_engine.py"),
            (LEO_SHARE / "realesrgan_upscale.py", "opt/leoraos/share/realesrgan_upscale.py"),
            (LEO_SHARE / "leora_fix.py", "opt/leoraos/share/leora_fix.py"),
            (LEO_SHARE / "leora_mem.py", "opt/leoraos/share/leora_mem.py"),
            (LEO_SHARE / "leoos_i18n.py", "opt/leoraos/share/leoos_i18n.py"),
            (HOME / ".local/bin/leoos-ctl", "usr/local/bin/leora-ctl"),
        ],
        "dirs": [
            (LEO_SHARE / "leora_ui", "opt/leoraos/share/leora_ui"),
            (LEO_SHARE / "ui_v6", "opt/leoraos/share/ui_v6"),
        ],
        "launcher": ("leora-mem", "opt/leoraos/share/leora_mem.py"),
    },
    {
        "pkg": "leora-finder",
        "title": "LeoraFinder",
        "deps": "leora-runtime, python3-pyqt5",
        "desc": "Gestor de archivos Liquid Glass con Cover Flow, columnas Miller, vista rápida y alertas siempre encima.",
        "files": [(LEO_SHARE / "finder_clouds.py", "opt/leoraos/share/finder_clouds.py"),
                  (LEO_SHARE / "finder_volumes.py", "opt/leoraos/share/finder_volumes.py")],
        "dirs": [(LEO_SHARE / "finder", "opt/leoraos/share/finder"),
                 (LEO_SHARE / "finder_app", "opt/leoraos/share/finder_app")],
        "launcher_mod": ("leora-finder", "finder_app.window"),
        "desktop": ("LeoraFinder", "Gestor de archivos Liquid Glass", "leora-finder", "system-file-manager", "System;FileManager;"),
    },
    {
        "pkg": "leora-tv",
        "title": "LeoraTV",
        "deps": "leora-runtime, python3-pyqt5, mpv | vlc, ffmpeg",
        "desc": "Centro multimedia estilo Apple TV+ con TV en vivo, series, reanudación exacta y descargas Sin conexión.",
        "files": [(LEO_SHARE / "appletv_backend.py", "opt/leoraos/share/appletv_backend.py")],
        "dirs": [(LEO_SHARE / "appletv_app", "opt/leoraos/share/appletv_app")],
        "launcher_mod": ("leora-tv", "appletv_app.window"),
        "desktop": ("Leora TV", "Cine, Series y biblioteca Sin conexión", "leora-tv", "video-television", "AudioVideo;Video;"),
    },
    {
        "pkg": "leora-music",
        "title": "Leora Música",
        "deps": "leora-runtime, python3-pyqt5, mpv | vlc, ffmpeg",
        "desc": "Reproductor musical Liquid Glass con letras sincronizadas .lrc offline, crossfade y descargas en cola.",
        "files": [(LEO_SHARE / "music_accounts.py", "opt/leoraos/share/music_accounts.py")],
        "dirs": [(LEO_SHARE / "musica_app", "opt/leoraos/share/musica_app")],
        "launcher_mod": ("leora-music", "musica_app.window"),
        "desktop": ("Leora Música", "Música, letras sincronizadas y modo offline", "leora-music", "multimedia-audio-player", "AudioVideo;Audio;"),
    },
    {
        "pkg": "leora-spotlight",
        "title": "Leora Buscar (Spotlight)",
        "deps": "leora-runtime, python3-pyqt5",
        "desc": "Buscador flotante multimonitor de apps, archivos, notas, calculadora y acciones rápidas.",
        "files": [],
        "dirs": [(LEO_SHARE / "leora_spotlight", "opt/leoraos/share/leora_spotlight")],
        "launcher_mod": ("leora-spotlight", "leora_spotlight"),
        "desktop": ("Leora Buscar", "Buscador rápido multimonitor estilo Spotlight", "leora-spotlight", "system-search", "Utility;"),
    },
    {
        "pkg": "leora-brisadock",
        "title": "BrisaDock",
        "deps": "python3, python3-pyside6.qtwidgets | python3-venv",
        "desc": "Dock flotante Liquid Glass multimonitor con magnificación, pilas de carpetas y panel de Aplicaciones.",
        "files": [],
        "dirs": [(HOME / ".local/share/brisadock/src", "opt/leoraos/brisadock/src")],
        "launcher": ("brisadock-leora", "opt/leoraos/brisadock/src/dock.py"),
        "desktop": ("BrisaDock", "Dock flotante Liquid Glass multimonitor", "brisadock-leora", "preferences-desktop", "System;"),
    },
    {
        "pkg": "leora-aitana",
        "title": "Aitana AI",
        "deps": "leora-runtime, python3-pyqt5, ffmpeg",
        "desc": "Asistente de voz local-first con Skydive Pilot, Cicada intérprete de llamadas, FreeLLM Router y Segundo Cerebro.",
        "files": [],
        "dirs": [(HOME / "Aitana/src", "opt/leoraos/aitana/src")],
        "launcher": ("leora-aitana", "opt/leoraos/aitana/src/jarvis_gui.py"),
        "desktop": ("Aitana AI", "Asistente de voz y copiloto local LeoraOS", "leora-aitana", "assistant", "Utility;"),
    },
    {
        "pkg": "leora-shorts-studio",
        "title": "ShortsStudio",
        "deps": "python3, python3-pil, ffmpeg",
        "desc": "Fábrica local gratuita de YouTube Shorts (9:16) y vídeos largos (16:9) con subtítulos karaoke y YouTube API v3.",
        "files": [(HOME / "ShortsStudio/README.md", "opt/leoraos/shorts-studio/README.md")],
        "dirs": [(HOME / "ShortsStudio/src", "opt/leoraos/shorts-studio/src")],
        "launcher": ("shorts-studio", "opt/leoraos/shorts-studio/src/shorts_cli.py"),
        "desktop": ("ShortsStudio", "Fábrica local de vídeos 9:16 y 16:9", "shorts-studio", "video-x-generic", "AudioVideo;"),
    },
    {
        "pkg": "leora-mobile-hub",
        "title": "Leora Ecosistema Móvil",
        "deps": "leora-runtime, python3-pyqt5",
        "desc": "Puente Continuity PC <-> Android/Tablet: portapapeles universal, LeoraDrop Wi-Fi, mando multimedia y personalización Flowers Gate.",
        "files": [
            (LEO_SHARE / "leora_mobile_bridge.py", "opt/leoraos/share/leora_mobile_bridge.py"),
            (LEO_SHARE / "leora_phonebox.py", "opt/leoraos/share/leora_phonebox.py"),
        ],
        "dirs": [(ROOT / "site" / "mobile", "opt/leoraos/mobile")],
        "launcher": ("leora-mobile-hub", "opt/leoraos/share/leora_mobile_bridge.py"),
        "desktop": ("Leora Ecosistema Móvil", "Conecta tu móvil o tablet Android con tu LeoraPC", "leora-mobile-hub", "phone", "Network;Utility;"),
    },
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_exec(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    os.chmod(path, 0o755)


def _normalize_perms(root: Path) -> None:
    os.chmod(root, 0o755)
    for dirpath, dirnames, filenames in os.walk(root):
        dp = Path(dirpath)
        os.chmod(dp, 0o755)
        for fn in filenames:
            fp = dp / fn
            if fp.is_symlink():
                continue
            in_bin = "usr/local/bin" in fp.relative_to(root).as_posix()
            os.chmod(fp, 0o755 if in_bin else 0o644)


def build_one(spec: dict) -> dict:
    pkg = spec["pkg"]
    deb_name = f"{pkg}_{VERSION}_all.deb"
    deb_out = OUT_DIR / deb_name
    with tempfile.TemporaryDirectory(prefix=f"deb-{pkg}-") as td:
        root = Path(td) / pkg
        (root / "DEBIAN").mkdir(parents=True)
        os.chmod(root, 0o755)
        os.chmod(root / "DEBIAN", 0o755)

        for src, rel in spec.get("files", []):
            if src.is_file():
                dst = root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

        for src, rel in spec.get("dirs", []):
            if src.is_dir():
                dst = root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(src, dst, ignore=IGNORE_PATTERNS, dirs_exist_ok=True)

        if "launcher_mod" in spec:
            bin_name, mod_name = spec["launcher_mod"]
            _write_exec(
                root / "usr/local/bin" / bin_name,
                f"#!/usr/bin/env bash\nexport PYTHONPATH=\"/opt/leoraos/share:${{PYTHONPATH:-}}\"\nexec /usr/bin/python3 -m {mod_name} \"$@\"\n",
            )
        elif "launcher" in spec:
            bin_name, rel_py = spec["launcher"]
            _write_exec(
                root / "usr/local/bin" / bin_name,
                f"#!/usr/bin/env bash\nexport PYTHONPATH=\"/opt/leoraos/share:${{PYTHONPATH:-}}\"\nexec /usr/bin/python3 \"/{rel_py}\" \"$@\"\n",
            )

        if "desktop" in spec:
            name, comment, exe, icon, cats = spec["desktop"]
            dp = root / "usr/share/applications" / f"{pkg}.desktop"
            dp.parent.mkdir(parents=True, exist_ok=True)
            dp.write_text(
                f"[Desktop Entry]\nType=Application\nName={name}\nComment={comment}\nExec={exe}\nIcon={icon}\nCategories={cats}\nTerminal=false\n",
                encoding="utf-8",
            )

        control = "\n".join([
            f"Package: {pkg}",
            f"Version: {VERSION}",
            "Section: utils",
            "Priority: optional",
            "Architecture: all",
            f"Depends: {spec['deps']}",
            "Maintainer: Hollman Leonardo <leoraos@local>",
            f"Description: {spec['title']}",
            f" {spec['desc']}",
            "",
        ])
        (root / "DEBIAN/control").write_text(control, encoding="utf-8")
        _normalize_perms(root)
        subprocess.run(["dpkg-deb", "--build", "--root-owner-group", str(root), str(deb_out)], check=True, stdout=subprocess.DEVNULL)

    return {
        "pkg": pkg,
        "title": spec["title"],
        "filename": deb_name,
        "url": f"downloads/{deb_name}",
        "size_kb": round(deb_out.stat().st_size / 1024.0, 1),
        "sha256": _sha256(deb_out),
    }


def main() -> int:
    os.umask(0o022)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg_src = ROOT / "config" / "release-links.json"
    if cfg_src.is_file():
        shutil.copy2(cfg_src, ROOT / "site" / "release-links.json")
    manifest = []
    sha_lines = []
    for spec in PACKAGES:
        info = build_one(spec)
        manifest.append(info)
        sha_lines.append(f"{info['sha256']}  {info['filename']}")
        print(f"✓ {info['filename']} ({info['size_kb']} KB)")

    (OUT_DIR / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    (OUT_DIR / "manifest.json").write_text(json.dumps({"version": VERSION, "packages": manifest}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Universal 1-line helper script for Linux users installing any individual .deb
    _write_exec(
        OUT_DIR / "install-leora-app.sh",
        """#!/usr/bin/env bash
set -euo pipefail
APP="${1:-leora-finder}"
BASE_URL="${LEORA_BASE_URL:-.}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "→ Instalando LeoraOS Runtime + ${APP}…"
for p in leora-runtime "$APP"; do
  if [[ "$BASE_URL" == http* ]]; then
    curl -fsSL "${BASE_URL}/downloads/${p}_1.0.0_all.deb" -o "$TMP/${p}.deb"
  else
    cp "${BASE_URL}/${p}_1.0.0_all.deb" "$TMP/${p}.deb"
  fi
done
sudo apt update && sudo apt install -y "$TMP/leora-runtime.deb" "$TMP/${APP}.deb"
echo "✓ ${APP} instalado correctamente."
""",
    )
    print(f"TOTAL_DEBS_BUILT={len(manifest)} -> {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

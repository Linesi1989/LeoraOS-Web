#!/usr/bin/env python3
"""Sync real LeoraOS Flowers Gate SVG icons and optimized hero wallpapers into LeoraOS-Web/site/assets."""
from __future__ import annotations

from pathlib import Path
import shutil
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "site" / "assets"
ICONS_OUT = ASSETS / "icons"
ICON_SRC = Path.home() / ".local/share/icons/LeoraOS-Dark/scalable/apps"
ALT_ICON_SRC = Path.home() / ".local/share/icons/leoos"
WP_SRC = Path.home() / ".local/share/leoos/wallpapers-flowersgate"

ICON_MAP = {
    "leora-logo": ["leora-logo.svg"],
    "aitana": ["leora-ai.svg"],
    "finder": ["leora-files.svg", "leo-finder.svg"],
    "brisadock": ["leora-deck.svg", "leora-logo.svg"],
    "spotlight": ["leora-preview.svg", "leora-logo.svg"],
    "tv": ["leora-tv.svg", "appletv-mac.svg"],
    "music": ["leora-music.svg", "leo-music.svg"],
    "settings": ["leora-settings.svg", "leora-monitor.svg"],
    "notes": ["leora-notes.svg", "leo-notes.svg"],
    "calendar": ["leora-calendar.svg", "leo-calendar.svg"],
    "photos": ["leora-photos.svg", "leo-photos.svg"],
    "maps": ["leora-maps.svg", "leo-maps.svg"],
    "monitor": ["leora-monitor.svg"],
    "drop": ["leora-drop.svg"],
    "shorts": ["leora-media.svg"],
    "games": ["leora-ragnarok.svg", "leora-games.svg", "leora-chess.svg"],
    "chess": ["leora-chess.svg", "leo-chess.svg"],
    "cards": ["leora-cards.svg", "leocards.svg"],
}


def _find_icon(candidates: list[str]) -> Path | None:
    for name in candidates:
        for base in (ICON_SRC, ALT_ICON_SRC):
            p = base / name
            if p.is_file():
                return p
    return None


def main() -> int:
    ICONS_OUT.mkdir(parents=True, exist_ok=True)
    copied = 0
    for key, cands in ICON_MAP.items():
        src = _find_icon(cands)
        if src:
            shutil.copy2(src, ICONS_OUT / f"{key}.svg")
            copied += 1

    # Create fast web-optimized 1920px hero images (Night & Day Flowers Gate)
    for src_name, dst_name in (
        ("01-Flowers-Gate-Leo-Arco-Noche.jpg", "hero-night.jpg"),
        ("01-Flowers-Gate-Leo-Arco.jpg", "hero-day.jpg"),
        ("07-Ciudad-Artes-Leon-Cosmico-Noche.jpg", "bento-ai.jpg"),
    ):
        src_p = WP_SRC / src_name
        if src_p.is_file():
            img = Image.open(src_p).convert("RGB")
            img.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
            img.save(ASSETS / dst_name, format="JPEG", quality=84, optimize=True, progressive=True)

    # Generate Android Phone (9:16) & Tablet (16:10) Flowers Gate wallpapers + Mobile Pack ZIP
    packs_dir = ROOT / "site" / "mobile" / "packs"
    packs_dir.mkdir(parents=True, exist_ok=True)
    generated_wps: list[Path] = []

    def _crop_save(src_p: Path, dst_p: Path, tw: int, th: int) -> None:
        if not src_p.is_file():
            return
        img = Image.open(src_p).convert("RGB")
        iw, ih = img.size
        scale = max(tw / iw, th / ih)
        nw, nh = int(round(iw * scale)), int(round(ih * scale))
        resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
        left = max(0, (nw - tw) // 2)
        top = max(0, (nh - th) // 2)
        resized.crop((left, top, left + tw, top + th)).save(dst_p, format="JPEG", quality=86, optimize=True, progressive=True)
        generated_wps.append(dst_p)

    _crop_save(WP_SRC / "01-Flowers-Gate-Leo-Arco-Noche.jpg", packs_dir / "wallpaper-night-phone.jpg", 1080, 1920)
    _crop_save(WP_SRC / "01-Flowers-Gate-Leo-Arco.jpg", packs_dir / "wallpaper-day-phone.jpg", 1080, 1920)
    _crop_save(WP_SRC / "01-Flowers-Gate-Leo-Arco-Noche.jpg", packs_dir / "wallpaper-night-tablet.jpg", 1920, 1200)
    _crop_save(WP_SRC / "01-Flowers-Gate-Leo-Arco.jpg", packs_dir / "wallpaper-day-tablet.jpg", 1920, 1200)

    pack_zip = packs_dir / "LeoraOS-Mobile-Pack.zip"
    with zipfile.ZipFile(pack_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for svg in sorted(ICONS_OUT.glob("*.svg")):
            zf.write(svg, f"LeoraOS-Icons-SVG/{svg.name}")
        for wp in generated_wps:
            zf.write(wp, f"Wallpapers-Flowers-Gate/{wp.name}")
        zf.writestr(
            "LEEME-ANDROID-TABLET.txt",
            "LeoraOS 1 Flowers Gate — Pack de Personalización Android & Tablet\n"
            "=================================================================\n\n"
            "1. Aplica tu fondo favorito de Wallpapers-Flowers-Gate/ en pantalla de inicio y bloqueo.\n"
            "2. Usa los iconos de LeoraOS-Icons-SVG/ con Samsung Theme Park, Lawnchair o Nova Launcher.\n"
            "3. Abre la web LeoraOS Companion (/mobile/) en tu navegador Android y toca '+ Instalar App'.\n"
            "4. En tu LeoraPC abre 'Leora Ecosistema Móvil' (leora-mobile-hub) y escanea el QR.\n",
        )

    cfg_src = ROOT / "config" / "release-links.json"
    if cfg_src.is_file():
        shutil.copy2(cfg_src, ROOT / "site" / "release-links.json")

    print(f"ASSETS_SYNCED_OK: {copied} SVG icons + hero + {len(generated_wps)} mobile wallpapers + {pack_zip.name} -> {ASSETS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

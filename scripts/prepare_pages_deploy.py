#!/usr/bin/env python3
"""Prepara y publica LeoraOS-Web en GitHub Pages (0 EUR/mes) + GitHub Releases para APKs > 50 MB."""
from __future__ import annotations

import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
LARGE_APKS = (
    "LeoraIOS-Android.apk",
    "LeoraChess-Android.apk",
    "LeoraRagnarok-Android.apk",
)


def rewrite_large_apk_urls(github_repo: str, tag: str) -> None:
    """Apunta los 3 APKs > 50 MB a descargas directas gratuitas de GitHub Releases (hasta 2 GB/archivo)."""
    base = f"https://github.com/{github_repo.strip('/')}/releases/download/{tag}"
    for rel in ("index.html", "mobile/index.html"):
        p = SITE / rel
        txt = p.read_text(encoding="utf-8")
        for apk in LARGE_APKS:
            txt = re.sub(
                rf'(?:href=")(?:\.\./)?downloads/{re.escape(apk)}"',
                f'href="{base}/{apk}"',
                txt,
            )
            txt = re.sub(
                rf'href="https://github\.com/[^"]+/releases/download/[^"]+/{re.escape(apk)}"',
                f'href="{base}/{apk}"',
                txt,
            )
        p.write_text(txt, encoding="utf-8")
    print(f"REWRITTEN_LARGE_APKS_TO_RELEASES -> {base}/<apk>")


def main() -> int:
    ap = argparse.ArgumentParser(description="Conecta los APKs grandes (>50 MB) a GitHub Releases para GitHub Pages.")
    ap.add_argument("github_repo", help="Formato: usuario/LeoraOS-Web")
    ap.add_argument("--tag", default="v1.0.0", help="Etiqueta del Release en GitHub (ej. v1.0.0)")
    args = ap.parse_args()
    rewrite_large_apk_urls(args.github_repo, args.tag)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

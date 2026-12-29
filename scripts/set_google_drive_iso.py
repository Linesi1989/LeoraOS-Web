#!/usr/bin/env python3
"""Connect your Google Drive ISO share URL + optional local ISO SHA-256 into LeoraOS-Web."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent
CFG_PATH = ROOT / "config" / "release-links.json"
SITE_CFG = ROOT / "site" / "release-links.json"


def extract_drive_id(url: str) -> str:
    for pat in (
        r"/file/d/([a-zA-Z0-9_-]{15,})",
        r"[?&]id=([a-zA-Z0-9_-]{15,})",
        r"^([a-zA-Z0-9_-]{20,})$",
    ):
        m = re.search(pat, url.strip())
        if m:
            return m.group(1)
    return ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Configure Google Drive ISO direct download link for LeoraOS-Web")
    ap.add_argument("drive_url", help="Enlace compartido de Google Drive o ID del archivo ISO")
    ap.add_argument("--iso", default="", help="Ruta local al archivo .iso para calcular tamaño y SHA-256 reales")
    ap.add_argument("--sha256", default="", help="SHA-256 manual si no pasas --iso")
    ap.add_argument("--size", default="", help="Tamaño legible manual (ej. '3.9 GB')")
    args = ap.parse_args()

    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8")) if CFG_PATH.is_file() else {}
    fid = extract_drive_id(args.drive_url)
    if fid:
        cfg["iso_google_drive_id"] = fid
        cfg["iso_google_drive_url"] = f"https://drive.google.com/uc?export=download&id={fid}"
        cfg["iso_google_drive_view_url"] = f"https://drive.google.com/file/d/{fid}/view?usp=sharing"
    else:
        cfg["iso_google_drive_url"] = args.drive_url.strip()

    if args.iso:
        p = Path(args.iso).expanduser().resolve()
        if not p.is_file():
            raise SystemExit(f"No se encontró la ISO local: {p}")
        cfg["iso_filename"] = p.name
        cfg["iso_size_label"] = f"{p.stat().st_size / (1024**3):.2f} GB"
        print(f"Calculando SHA-256 de {p.name} ({cfg['iso_size_label']})…")
        cfg["iso_sha256"] = sha256_file(p)
    else:
        if args.sha256:
            cfg["iso_sha256"] = args.sha256.strip()
        if args.size:
            cfg["iso_size_label"] = args.size.strip()

    cfg["iso_ready"] = True
    cfg["updated_at"] = date.today().isoformat()

    raw = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    CFG_PATH.write_text(raw, encoding="utf-8")
    shutil.copy2(CFG_PATH, SITE_CFG)
    print(f"ISO_CONFIG_UPDATED_OK -> {cfg['iso_google_drive_url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""LeoraOS Release Gate (Rattle + NOCA) — Full pre-publish verification of 9 .deb packages, APT repo & Web."""
from __future__ import annotations

import ast
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DL = SITE / "downloads"
APT = SITE / "apt"

SECRET_RE = re.compile(r"(?:AIza[0-9A-Za-z\-_]{25,}|sk-[A-Za-z0-9\-_]{20,}|ghp_[A-Za-z0-9]{25,}|gsk_[A-Za-z0-9]{20,})")
REQUIRED_BUNDLED = (
    "opt/leoraos/share/leo_cast_v2.py",
    "opt/leoraos/share/leora_phonebox.py",
    "opt/leoraos/aitana/src/os_core/action_verifier.py",
    "opt/leoraos/aitana/src/os_core/os_orchestrator.py",
    "opt/leoraos/aitana/src/os_core/self_heal_watchdog.py",
    "opt/leoraos/mobile/phonebox.js",
)


def audit_debs() -> dict:
    debs = sorted(DL.glob("*.deb"))
    if len(debs) < 9:
        return {"ok": False, "error": f"Expected >= 9 .deb packages, found {len(debs)}"}
    seen_paths: dict[str, str] = {}
    collisions, syntax_errs, path_leaks, secret_leaks = [], [], [], []
    all_files: set[str] = set()

    with tempfile.TemporaryDirectory(prefix="leora-gate-") as td:
        for deb in debs:
            out = Path(td) / deb.stem
            subprocess.run(["dpkg-deb", "-x", str(deb), str(out)], check=True)
            for p in out.rglob("*"):
                if not p.is_file():
                    continue
                rel = p.relative_to(out).as_posix()
                all_files.add(rel)
                if rel in seen_paths:
                    collisions.append(f"{rel} ({seen_paths[rel]} vs {deb.name})")
                seen_paths[rel] = deb.name
                if p.suffix == ".py":
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                    try:
                        ast.parse(txt, filename=rel)
                    except SyntaxError as e:
                        syntax_errs.append(f"{deb.name}:{rel}:{e.lineno}")
                    if "/home/leonardo/" in txt:
                        path_leaks.append(f"{deb.name}:{rel}")
                    if SECRET_RE.search(txt):
                        secret_leaks.append(f"{deb.name}:{rel}")

    missing_req = [r for r in REQUIRED_BUNDLED if r not in all_files]
    ok = not (collisions or syntax_errs or path_leaks or secret_leaks or missing_req)
    return {
        "ok": ok,
        "deb_count": len(debs),
        "unique_files": len(all_files),
        "collisions": collisions[:10],
        "syntax_errors": syntax_errs[:10],
        "home_path_leaks": path_leaks[:10],
        "secret_leaks": secret_leaks[:10],
        "missing_required": missing_req,
    }


def audit_web_and_apt() -> dict:
    errors = []
    for js in sorted(SITE.rglob("*.js")):
        r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
        if r.returncode != 0:
            errors.append(f"JS syntax {js.relative_to(SITE)}: {r.stderr.strip()[:120]}")

    for html_rel in ("index.html", "mobile/index.html", "privacy.html"):
        hp = SITE / html_rel
        if not hp.is_file():
            errors.append(f"Missing {html_rel}")
            continue
        html = hp.read_text(encoding="utf-8", errors="ignore")
        for attr in re.findall(r'(?:src|href)="([^"]+)"', html):
            if attr.startswith(("http://", "https://", "#", "mailto:", "data:")):
                continue
            clean = attr.split("?")[0].split("#")[0]
            if not clean:
                continue
            target = (hp.parent / clean).resolve()
            if not target.exists():
                errors.append(f"Broken link in {html_rel}: {attr}")

    # Verify GPG-signed APT InRelease if gpgv is present
    apt_sig_ok = False
    inrel = APT / "dists" / "stable" / "InRelease"
    key = APT / "leoraos-archive-keyring.gpg"
    if inrel.is_file() and key.is_file():
        r = subprocess.run(["gpgv", "--keyring", str(key), str(inrel)], capture_output=True, text=True)
        apt_sig_ok = r.returncode == 0
        if not apt_sig_ok:
            errors.append(f"APT GPG signature failed: {r.stderr.strip()[:120]}")
    else:
        errors.append("Missing APT InRelease or keyring")

    return {"ok": len(errors) == 0 and apt_sig_ok, "apt_gpg_verified": apt_sig_ok, "errors": errors[:15]}


def main() -> int:
    deb_rep = audit_debs()
    web_rep = audit_web_and_apt()
    rep = {"ok": bool(deb_rep["ok"] and web_rep["ok"]), "debs": deb_rep, "web_apt": web_rep}
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

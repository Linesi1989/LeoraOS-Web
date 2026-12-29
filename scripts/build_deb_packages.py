#!/usr/bin/env python3
"""Build clean, multi-user, standalone .deb packages for all 19 LeoraOS Linux packages."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "site" / "downloads"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from store_catalog import RELEASES_BASE, VERSION, get_deb_packages  # noqa: E402

IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "*.pyc", "*.pyo", ".git", ".venv", "venv",
    "output", "_build", "cache", "perfiles", "session_data", "*.log",
    "client_secret*.json", "*.secret", "secrets.json", ".env", ".env.*",
    "*_token.json", "token.json", "youtube_token.json",
    "demonslayer", "onepiece", "pokemon", "naruto", "dragonball",
)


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


def _sanitize_user_paths(root: Path) -> None:
    """Replace hardcoded /home/leonardo/.local/share/leoos paths inside packaged .py files."""
    for pyf in root.rglob("*.py"):
        if pyf.is_symlink():
            continue
        try:
            txt = pyf.read_text(encoding="utf-8")
        except Exception:
            continue
        if "/home/leonardo/.local/share/leoos" in txt:
            pyf.write_text(txt.replace("/home/leonardo/.local/share/leoos", "/opt/leoraos/share"), encoding="utf-8")


def _normalize_perms(root: Path) -> None:
    os.chmod(root, 0o755)
    for dirpath, _dirnames, filenames in os.walk(root):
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
        elif "launcher_py_expr" in spec:
            bin_name, expr = spec["launcher_py_expr"]
            _write_exec(
                root / "usr/local/bin" / bin_name,
                f"#!/usr/bin/env bash\nexport PYTHONPATH=\"/opt/leoraos/share:${{PYTHONPATH:-}}\"\nexec /usr/bin/python3 -c {expr!r} \"$@\"\n",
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
            "Maintainer: Hollman Leonardo Ballen Atencia <linesielorigina@gmail.com>",
            f"Description: {spec['title']}",
            f" {spec['desc']}",
            "",
        ])
        (root / "DEBIAN/control").write_text(control, encoding="utf-8")
        _sanitize_user_paths(root)
        _normalize_perms(root)
        subprocess.run(["dpkg-deb", "--build", "--root-owner-group", str(root), str(deb_out)], check=True, stdout=subprocess.DEVNULL)

    return {
        "pkg": pkg,
        "title": spec["title"],
        "filename": deb_name,
        "url": f"downloads/{deb_name}",
        "github_release_url": f"{RELEASES_BASE}/{deb_name}",
        "size_kb": round(deb_out.stat().st_size / 1024.0, 1),
        "sha256": _sha256(deb_out),
    }


def main() -> int:
    os.umask(0o022)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg_src = ROOT / "config" / "release-links.json"
    if cfg_src.is_file():
        shutil.copy2(cfg_src, ROOT / "site" / "release-links.json")

    packages = get_deb_packages(ROOT)
    manifest = []
    sha_lines = []
    for spec in packages:
        info = build_one(spec)
        manifest.append(info)
        sha_lines.append(f"{info['sha256']}  {info['filename']}")
        print(f"✓ {info['filename']:<32} {info['size_kb']:>8.1f} KB")

    (OUT_DIR / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    (OUT_DIR / "manifest.json").write_text(json.dumps({"version": VERSION, "packages": manifest}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _write_exec(
        OUT_DIR / "install-leora-app.sh",
        f"""#!/usr/bin/env bash
set -euo pipefail
APP="${{1:-leora-finder}}"
BASE_URL="${{LEORA_BASE_URL:-{RELEASES_BASE}}}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "→ Instalando LeoraOS Runtime + ${{APP}}…"
for p in leora-runtime "$APP"; do
  curl -fsSL "${{BASE_URL}}/${{p}}_{VERSION}_all.deb" -o "$TMP/${{p}}.deb"
done
sudo apt update && sudo apt install -y "$TMP/leora-runtime.deb" "$TMP/${{APP}}.deb"
echo "✓ ${{APP}} instalado correctamente."
""",
    )
    total_mb = sum(p["size_kb"] for p in manifest) / 1024.0
    print(f"TOTAL_DEBS_BUILT={len(manifest)} ({total_mb:.2f} MB total) -> {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

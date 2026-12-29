#!/usr/bin/env python3
"""Build a real, GPG-signed APT repository inside LeoraOS-Web/site/apt/ (0 EUR/mes static hosting)."""
from __future__ import annotations

import gzip
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DL_DIR = SITE / "downloads"
APT_DIR = SITE / "apt"
POOL_DIR = APT_DIR / "pool" / "main"
DIST_DIR = APT_DIR / "dists" / "stable"
GNUPG_DIR = Path.home() / ".local" / "share" / "leoraos-signing" / "gnupg"
KEY_UID = "LeoraOS Official Release Signing Key <release@leoraos.org>"


def _ensure_gpg_key() -> tuple[bool, dict]:
    env = os.environ.copy()
    GNUPG_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(GNUPG_DIR, 0o700)
    env["GNUPGHOME"] = str(GNUPG_DIR)
    if not shutil.which("gpg"):
        return False, env

    chk = subprocess.run(["gpg", "--list-secret-keys", "--with-colons"], env=env, capture_output=True, text=True)
    if "sec:" not in (chk.stdout or ""):
        batch = "\n".join([
            "%no-protection",
            "Key-Type: RSA",
            "Key-Length: 3072",
            "Name-Real: LeoraOS Official Release Signing Key",
            "Name-Email: release@leoraos.org",
            "Expire-Date: 0",
            "%commit",
            "",
        ])
        res = subprocess.run(["gpg", "--batch", "--gen-key"], input=batch, text=True, env=env, capture_output=True)
        if res.returncode != 0:
            return False, env

    pub_out = APT_DIR / "leoraos-archive-keyring.gpg"
    subprocess.run(["gpg", "--yes", "--output", str(pub_out), "--export", "release@leoraos.org"], env=env, check=True)
    pub_asc = APT_DIR / "leoraos-archive-keyring.asc"
    subprocess.run(["gpg", "--yes", "--armor", "--output", str(pub_asc), "--export", "release@leoraos.org"], env=env, check=True)
    return True, env


def main() -> int:
    os.umask(0o022)
    debs = sorted(DL_DIR.glob("*.deb"))
    if not debs:
        raise SystemExit("No .deb files found in site/downloads. Run build_deb_packages.py first.")

    if APT_DIR.exists():
        shutil.rmtree(APT_DIR)
    POOL_DIR.mkdir(parents=True, exist_ok=True)

    for deb in debs:
        shutil.copy2(deb, POOL_DIR / deb.name)

    # Generate Packages & Packages.gz for both amd64 and all (so apt on x86_64 picks up Architecture: all cleanly)
    raw_pkgs = subprocess.check_output(
        ["dpkg-scanpackages", "--multiversion", "pool/main"],
        cwd=str(APT_DIR),
        stderr=subprocess.DEVNULL,
    )
    for arch in ("binary-amd64", "binary-all"):
        bdir = DIST_DIR / "main" / arch
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "Packages").write_bytes(raw_pkgs)
        with gzip.open(bdir / "Packages.gz", "wb") as gz:
            gz.write(raw_pkgs)

    # Generate Release file via apt-ftparchive
    rel_bytes = subprocess.check_output(
        [
            "apt-ftparchive",
            "-o", "APT::FTPArchive::Release::Origin=LeoraOS",
            "-o", "APT::FTPArchive::Release::Label=LeoraOS Official",
            "-o", "APT::FTPArchive::Release::Suite=stable",
            "-o", "APT::FTPArchive::Release::Codename=flowers-gate",
            "-o", "APT::FTPArchive::Release::Architectures=amd64 all",
            "-o", "APT::FTPArchive::Release::Components=main",
            "-o", "APT::FTPArchive::Release::Description=LeoraOS 1 Flowers Gate Official Native Apps APT Repository",
            "release",
            str(DIST_DIR),
        ],
        stderr=subprocess.DEVNULL,
    )
    rel_path = DIST_DIR / "Release"
    rel_path.write_bytes(rel_bytes)

    signed, env = _ensure_gpg_key()
    if signed:
        subprocess.run(
            ["gpg", "--batch", "--yes", "--digest-algo", "SHA256", "-abs", "-o", str(DIST_DIR / "Release.gpg"), str(rel_path)],
            env=env,
            check=True,
        )
        subprocess.run(
            ["gpg", "--batch", "--yes", "--digest-algo", "SHA256", "--clearsign", "-o", str(DIST_DIR / "InRelease"), str(rel_path)],
            env=env,
            check=True,
        )

    # 1-line installer script for Ubuntu / Debian / Linux Mint / Pop!_OS
    setup_sh = APT_DIR / "setup-leora-apt.sh"
    setup_sh.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
REPO_URL="${1:-${LEORA_APT_URL:-}}"
if [[ -z "$REPO_URL" ]]; then
  echo "Uso: curl -fsSL https://TU-WEB/apt/setup-leora-apt.sh | sudo bash -s -- https://TU-WEB/apt"
  exit 1
fi
REPO_URL="${REPO_URL%/}"
echo "→ Añadiendo repositorio oficial APT de LeoraOS ($REPO_URL)…"
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "$REPO_URL/leoraos-archive-keyring.gpg" | sudo tee /etc/apt/keyrings/leoraos.gpg >/dev/null
sudo chmod 0644 /etc/apt/keyrings/leoraos.gpg
echo "deb [signed-by=/etc/apt/keyrings/leoraos.gpg] $REPO_URL stable main" | sudo tee /etc/apt/sources.list.d/leoraos.list >/dev/null
sudo apt update
echo "✓ Repositorio LeoraOS listo. Instala cualquier app, por ejemplo:"
echo "  sudo apt install leora-music leora-tv leora-finder leora-spotlight leora-mobile-hub"
""",
        encoding="utf-8",
    )
    os.chmod(setup_sh, 0o755)
    print(f"APT_REPO_BUILT_OK: {len(debs)} debs, signed={signed} -> {APT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

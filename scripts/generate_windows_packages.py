#!/usr/bin/env python3
"""Generate clean Windows launchers, PowerShell builders, and GitHub Actions Windows CI workflows for all 17 LeoraOS apps."""
from __future__ import annotations

from pathlib import Path
import json
import py_compile
import sys

REPOS_ROOT = Path("/home/leonardo/LeoraOS-Publish/repos")

# (repo, exe_name, display_name, mode, entry, data_dirs, deps, windowed)
APPS = [
    ("brisadock--linux", "BrisaDock", "BrisaDock", "script", "src/dock.py", ["src"], ["PySide6>=6.6", "pyinstaller>=6.0"], True),
    ("LeoraTV", "LeoraTV", "Leora TV", "pkg", "desktop:appletv_app:main", ["desktop"], ["PyQt5>=5.15", "requests>=2.31", "pyinstaller>=6.0"], True),
    ("LeoraMusic", "LeoraMusic", "Leora Music", "pkg", "desktop:musica_app:main", ["desktop"], ["PyQt5>=5.15", "requests>=2.31", "pyinstaller>=6.0"], True),
    ("LeoraLibros", "LeoraLibros", "Leora Libros", "pkg", "desktop:libros_app.window:main", ["desktop"], ["PyQt5>=5.15", "pymupdf>=1.24", "ebooklib>=0.18", "pyinstaller>=6.0"], True),
    ("LeoraAudiobooks", "LeoraAudiobooks", "Leora Audiobooks", "pkg", "desktop:audiobooks_app:run_audiobooks", ["desktop"], ["PyQt5>=5.15", "edge-tts>=6.1", "pyinstaller>=6.0"], True),
    ("LeoraHistorias", "LeoraHistorias", "Leora Historias", "pkg", "desktop:historias_app:run_historias", ["desktop"], ["PyQt5>=5.15", "requests>=2.31", "pyinstaller>=6.0"], True),
    ("LeoraFinder", "LeoraFinder", "Leora Finder", "pkg", "desktop:finder_app:main", ["desktop"], ["PyQt5>=5.15", "Pillow>=10.0", "pyinstaller>=6.0"], True),
    ("LeoraNotas", "LeoraNotas", "Leora Notas", "script", "desktop/bin/leora-notas", ["desktop"], ["PyQt5>=5.15", "pyinstaller>=6.0"], True),
    ("LeoraMaps", "LeoraMaps", "Leora Maps", "script", "desktop/bin/leora-mapas", ["desktop"], ["PyQt5>=5.15", "PyQtWebEngine>=5.15", "requests>=2.31", "pyinstaller>=6.0"], True),
    ("LeoraCards", "LeoraCards", "Leora Cards", "script", "desktop/bin/leocards-mac", ["desktop"], ["PyQt5>=5.15", "pyinstaller>=6.0"], True),
    ("LeoraArcade", "LeoraArcade", "Leora Arcade", "script", "desktop/bin/leoarcade-mac", ["desktop"], ["PyQt5>=5.15", "pyinstaller>=6.0"], True),
    ("LeoraDrop", "LeoraDrop", "Leora Drop", "script", "desktop/bin/leodrop-mac", ["desktop"], ["PyQt5>=5.15", "pyinstaller>=6.0"], True),
    ("LeoraChess", "LeoraChess", "Leora Chess 3D", "web", "desktop/leochess_web", ["desktop/leochess_web"], ["pywebview>=5.0", "pyinstaller>=6.0"], True),
    ("Leora-Ragnarok", "LeoraRagnarok", "Ragnarok de Leora", "web", "desktop/leomyth_web", ["desktop/leomyth_web"], ["pywebview>=5.0", "pyinstaller>=6.0"], True),
    ("LeoraDeck", "LeoraDeck", "Leora Deck", "script", "desktop/leodeck_daemon.py", ["desktop"], ["Pillow>=10.0", "qrcode>=7.4", "pyinstaller>=6.0"], False),
    ("Aitana-OS", "AitanaWritingTools", "Aitana Writing Tools", "script", "desktop/src/writing_tools_ui.py", ["desktop/src"], ["PyQt5>=5.15", "requests>=2.31", "pyinstaller>=6.0"], True),
    ("ShortsStudio", "ShortsStudio", "ShortsStudio CLI", "script", "src/shorts_cli.py", ["src"], ["requests>=2.31", "Pillow>=10.0", "edge-tts>=6.1", "pyinstaller>=6.0"], False),
]


def _render_launcher(exe_name: str, display_name: str, mode: str, entry: str) -> str:
    common = f'''#!/usr/bin/env python3
"""Cross-platform Windows launcher for {display_name} (LeoraOS Windows Suite)."""
from __future__ import annotations

import ctypes
import importlib
import os
from pathlib import Path
import runpy
import sys


def _base_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def _setup_windows_env(app_id: str) -> None:
    if os.name == "nt":
        appdata = Path(os.environ.get("APPDATA", str(Path.home()))) / "LeoraOS"
        appdata.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("XDG_CONFIG_HOME", str(appdata / "config"))
        os.environ.setdefault("XDG_DATA_HOME", str(appdata / "data"))
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"LeoraOS.{{app_id}}")
        except Exception:
            pass


def _ensure_paths(root: Path) -> None:
    for rel in ("desktop", "desktop/src", "src"):
        cand = root / rel
        if cand.is_dir() and str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
'''
    if mode == "web":
        body = f'''
def main() -> int:
    _setup_windows_env("{exe_name}")
    root = _base_dir()
    web_dir = root / "{entry}"
    if not web_dir.is_dir():
        raise FileNotFoundError(f"Web assets directory not found: {{web_dir}}")
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    import threading
    import webbrowser

    handler = partial(SimpleHTTPRequestHandler, directory=str(web_dir))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{{port}}/index.html"
    try:
        import webview
        webview.create_window("{display_name}", url, width=1280, height=800, min_size=(960, 600))
        webview.start()
    except Exception:
        webbrowser.open(url)
        input("{display_name} running at " + url + " — press Enter to quit...")
    finally:
        server.shutdown()
    return 0
'''
    elif mode == "pkg":
        sub, mod_name, fn_name = entry.split(":")
        body = f'''
def main() -> int:
    _setup_windows_env("{exe_name}")
    root = _base_dir()
    _ensure_paths(root)
    extra = root / "{sub}"
    if extra.is_dir() and str(extra) not in sys.path:
        sys.path.insert(0, str(extra))
    mod = importlib.import_module("{mod_name}")
    fn = getattr(mod, "{fn_name}")
    rc = fn()
    return int(rc) if isinstance(rc, int) else 0
'''
    else:
        body = f'''
def main() -> int:
    _setup_windows_env("{exe_name}")
    root = _base_dir()
    _ensure_paths(root)
    script = root / "{entry}"
    if not script.is_file():
        raise FileNotFoundError(f"Entry script not found: {{script}}")
    parent = str(script.parent)
    if parent not in sys.path:
        sys.path.insert(0, parent)
    runpy.run_path(str(script), run_name="__main__")
    return 0
'''
    return common + body + '\n\nif __name__ == "__main__":\n    raise SystemExit(main())\n'


def _render_ps1(exe_name: str, display_name: str, data_dirs: list[str], windowed: bool) -> str:
    add_data = " ".join(f'--add-data "{d};{d}"' for d in data_dirs)
    win_flag = "--windowed" if windowed else "--console"
    return f'''# Build standalone Windows x64 executable for {display_name}
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot
try {{
    python -m pip install --upgrade pip
    python -m pip install -r windows/requirements-windows.txt
    pyinstaller --noconfirm --clean --onedir {win_flag} --name "{exe_name}" {add_data} windows/launch.py
    $OutZip = "dist/{exe_name}-Windows-x64.zip"
    if (Test-Path $OutZip) {{ Remove-Item $OutZip -Force }}
    Compress-Archive -Path "dist/{exe_name}/*" -DestinationPath $OutZip
    Write-Host "Built: $OutZip"
}} finally {{
    Pop-Location
}}
'''


def _render_workflow(exe_name: str, display_name: str, data_dirs: list[str], windowed: bool) -> str:
    add_data = " ".join(f'--add-data "{d};{d}"' for d in data_dirs)
    win_flag = "--windowed" if windowed else "--console"
    return f'''name: Build Windows ({display_name})

on:
  workflow_dispatch:
  push:
    tags:
      - "v*"

jobs:
  build-windows:
    runs-on: windows-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install Windows build dependencies
        shell: pwsh
        run: |
          python -m pip install --upgrade pip
          python -m pip install -r windows/requirements-windows.txt

      - name: Build {exe_name}.exe with PyInstaller
        shell: pwsh
        run: |
          pyinstaller --noconfirm --clean --onedir {win_flag} --name "{exe_name}" {add_data} windows/launch.py
          if (-not (Test-Path "dist/{exe_name}/{exe_name}.exe")) {{
            throw "{exe_name}.exe was not generated!"
          }}
          Compress-Archive -Path "dist/{exe_name}/*" -DestinationPath "dist/{exe_name}-Windows-x64.zip"

      - name: Upload Windows Portable Artifact
        uses: actions/upload-artifact@v4
        with:
          name: {exe_name}-Windows-x64
          path: dist/{exe_name}-Windows-x64.zip
'''


def _render_readme(exe_name: str, display_name: str) -> str:
    return f'''# {display_name} — Windows 10 / 11 (x64)

## Descarga directa (recomendado)
1. Abre la pestaña **Actions → Build Windows ({display_name})** en GitHub (o **Releases**).
2. Descarga `{exe_name}-Windows-x64.zip`, descomprímelo y ejecuta `{exe_name}.exe`.

## Compilar localmente en Windows 10/11
Requisitos: Python 3.11+ en PATH.

```powershell
.\\windows\\build_windows.ps1
```

El paquete portátil quedará en `dist\\{exe_name}-Windows-x64.zip`.
'''


def main() -> int:
    report = []
    for repo, exe_name, display_name, mode, entry, data_dirs, deps, windowed in APPS:
        rdir = REPOS_ROOT / repo
        if not rdir.is_dir():
            report.append({"repo": repo, "ok": False, "error": "missing repo dir"})
            continue
        wdir = rdir / "windows"
        wfdir = rdir / ".github" / "workflows"
        wdir.mkdir(parents=True, exist_ok=True)
        wfdir.mkdir(parents=True, exist_ok=True)

        launch_py = wdir / "launch.py"
        launch_py.write_text(_render_launcher(exe_name, display_name, mode, entry), encoding="utf-8")
        (wdir / "requirements-windows.txt").write_text("\n".join(deps) + "\n", encoding="utf-8")
        (wdir / "build_windows.ps1").write_text(_render_ps1(exe_name, display_name, data_dirs, windowed), encoding="utf-8")
        (wdir / "README-WINDOWS.md").write_text(_render_readme(exe_name, display_name), encoding="utf-8")
        (wfdir / "build-windows.yml").write_text(_render_workflow(exe_name, display_name, data_dirs, windowed), encoding="utf-8")

        py_compile.compile(str(launch_py), doraise=True)
        report.append({"repo": repo, "exe": f"{exe_name}.exe", "mode": mode, "ok": True})

    # Master Windows Suite builder script
    master = Path("/home/leonardo/LeoraOS-Web/scripts/build_windows_all.ps1")
    lines = [
        "# Build all 17 LeoraOS Windows x64 applications from sibling repos",
        '$ErrorActionPreference = "Stop"',
        "$Repos = @(" + ", ".join(f'"{a[0]}"' for a in APPS) + ")",
        "foreach ($r in $Repos) {",
        '    $script = Join-Path (Join-Path $PSScriptRoot "../../LeoraOS-Publish/repos/$r") "windows/build_windows.ps1"',
        "    if (Test-Path $script) {",
        '        Write-Host "==> Building $r for Windows..."',
        "        & $script",
        "    }",
        "}",
    ]
    master.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"generated": len([x for x in report if x["ok"]]), "total": len(APPS), "apps": report}, indent=2))
    return 0 if all(x["ok"] for x in report) else 1


if __name__ == "__main__":
    raise SystemExit(main())

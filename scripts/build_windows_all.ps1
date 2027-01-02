# Build all 17 LeoraOS Windows x64 applications from sibling repos
$ErrorActionPreference = "Stop"
$Repos = @("brisadock--linux", "LeoraTV", "LeoraMusic", "LeoraLibros", "LeoraAudiobooks", "LeoraHistorias", "LeoraFinder", "LeoraNotas", "LeoraMaps", "LeoraCards", "LeoraArcade", "LeoraDrop", "LeoraChess", "Leora-Ragnarok", "LeoraDeck", "Aitana-OS", "ShortsStudio")
foreach ($r in $Repos) {
    $script = Join-Path (Join-Path $PSScriptRoot "../../LeoraOS-Publish/repos/$r") "windows/build_windows.ps1"
    if (Test-Path $script) {
        Write-Host "==> Building $r for Windows..."
        & $script
    }
}

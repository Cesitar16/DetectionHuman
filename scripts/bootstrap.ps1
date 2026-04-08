param(
    [switch]$Dev
)

$ErrorActionPreference = "Stop"

$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$envFile = Join-Path $projectRoot ".env"
$envExample = Join-Path $projectRoot ".env.example"
$runtimeDirs = @(
    (Join-Path $projectRoot "models"),
    (Join-Path $projectRoot "data\logs"),
    (Join-Path $projectRoot "data\snapshots")
)

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "No se encontro el comando 'python' en PATH. Instala Python 3.11+ y vuelve a intentar."
}

if (-not (Test-Path $venvPython)) {
    python -m venv (Join-Path $projectRoot ".venv")
}

& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r (Join-Path $projectRoot "requirements.txt")

if ($Dev) {
    & $venvPython -m pip install -r (Join-Path $projectRoot "requirements-dev.txt")
}

if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
    Copy-Item $envExample $envFile
}

foreach ($runtimeDir in $runtimeDirs) {
    New-Item -ItemType Directory -Force -Path $runtimeDir | Out-Null
}

Write-Host "Environment ready."
Write-Host "Next steps:"
Write-Host "  .\scripts\prepare_model.ps1"
Write-Host "  .\scripts\validate_camera.ps1"
Write-Host "  .\scripts\run_local.ps1"

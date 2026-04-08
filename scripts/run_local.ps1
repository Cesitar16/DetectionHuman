param(
    [switch]$SkipModelPreparation
)

$ErrorActionPreference = "Stop"

$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$envFile = Join-Path $projectRoot ".env"
$envExample = Join-Path $projectRoot ".env.example"

if (-not (Test-Path $venvPython)) {
    throw "No se encontro .venv. Ejecuta .\\scripts\\bootstrap.ps1 -Dev primero."
}

if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
    Copy-Item $envExample $envFile
}

$env:PYTHONPATH = Join-Path $projectRoot "src"

if (-not $SkipModelPreparation) {
    & $venvPython -m human_detection prepare-model
}

& $venvPython -m human_detection run

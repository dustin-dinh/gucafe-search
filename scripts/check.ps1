$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root "backend\.venv\Scripts\python.exe"
$Npm = "C:\Program Files\nodejs\npm.cmd"

Push-Location (Join-Path $Root "frontend")
try {
    & $Npm run lint
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Npm run typecheck
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Npm test -- --run
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Npm run build
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Npm audit --omit=dev
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

Push-Location (Join-Path $Root "backend")
try {
    & $Python -m pip check
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Python -m ruff check .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Python -m ruff format --check .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Python -m pytest
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

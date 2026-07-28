param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("check", "migrate", "seed", "smoke-test")]
    [string]$Action
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root "backend\.venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Không tìm thấy backend/.venv. Hãy cài backend dependencies trước."
}

& $Python (Join-Path $Root "backend\scripts\manage_database.py") $Action
exit $LASTEXITCODE

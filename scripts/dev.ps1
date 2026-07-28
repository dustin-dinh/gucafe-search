$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root "backend\.venv\Scripts\python.exe"
$Npm = "C:\Program Files\nodejs\npm.cmd"

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Chưa có backend/.venv. Xem README để cài dependencies."
}

$backend = Start-Process -FilePath $Python `
    -ArgumentList @("-m", "uvicorn", "app.main:app", "--reload") `
    -WorkingDirectory (Join-Path $Root "backend") -PassThru
$frontend = Start-Process -FilePath $Npm `
    -ArgumentList @("run", "dev") `
    -WorkingDirectory (Join-Path $Root "frontend") -PassThru

Write-Host "Frontend: http://localhost:5173"
Write-Host "Backend:  http://localhost:8000"
Write-Host "Nhấn Ctrl+C để dừng."
try {
    Wait-Process -Id $backend.Id, $frontend.Id
} finally {
    Stop-Process -Id $backend.Id, $frontend.Id -ErrorAction SilentlyContinue
}

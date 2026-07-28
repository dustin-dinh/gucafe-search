param(
    [string]$FrontendUrl = $env:FRONTEND_URL,
    [string]$BackendUrl = $env:BACKEND_URL,
    [string]$KnownSlug = "goc-nho-uit"
)

$ErrorActionPreference = "Stop"
$TimeoutSeconds = 20

if (-not $FrontendUrl -or -not $BackendUrl) {
    throw "FRONTEND_URL and BACKEND_URL are required."
}

$FrontendUrl = $FrontendUrl.TrimEnd("/")
$BackendUrl = $BackendUrl.TrimEnd("/")

function Invoke-Check {
    param(
        [string]$Label,
        [string]$Uri,
        [hashtable]$Headers = @{},
        [string]$Method = "GET"
    )

    $response = Invoke-WebRequest -UseBasicParsing -Uri $Uri -Method $Method `
        -Headers $Headers -TimeoutSec $TimeoutSeconds
    if ($response.StatusCode -lt 200 -or $response.StatusCode -ge 300) {
        throw "$Label returned HTTP $($response.StatusCode)."
    }
    Write-Host "PASS $Label"
    return $response
}

$health = $null
for ($attempt = 1; $attempt -le 6; $attempt++) {
    try {
        $health = Invoke-Check "backend /health" "$BackendUrl/health"
        break
    } catch {
        if ($attempt -eq 6) {
            throw
        }
        Write-Host "WAIT backend cold start ($attempt/6)"
        Start-Sleep -Seconds 5
    }
}

Invoke-Check "backend /api/v1/health" "$BackendUrl/api/v1/health" | Out-Null
Invoke-Check "backend cafe list" "$BackendUrl/api/v1/cafes" | Out-Null
Invoke-Check "backend vibe filter" `
    "$BackendUrl/api/v1/cafes?vibes=study" | Out-Null
Invoke-Check "backend cafe detail" `
    "$BackendUrl/api/v1/cafes/$KnownSlug" | Out-Null
Invoke-Check "frontend home" "$FrontendUrl/" | Out-Null
Invoke-Check "frontend direct detail route" `
    "$FrontendUrl/cafes/$KnownSlug" | Out-Null

$cors = Invoke-Check "production CORS preflight" "$BackendUrl/api/v1/cafes" `
    -Method "OPTIONS" `
    -Headers @{
        Origin = $FrontendUrl
        "Access-Control-Request-Method" = "GET"
    }
if ($cors.Headers["Access-Control-Allow-Origin"] -ne $FrontendUrl) {
    throw "CORS origin mismatch."
}

Write-Host "PASS production smoke test"

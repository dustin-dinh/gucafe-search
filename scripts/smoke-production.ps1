param(
    [string]$FrontendUrl = $env:FRONTEND_URL,
    [string]$BackendUrl = $env:BACKEND_URL,
    [string]$KnownSlug = "goc-nho-uit",
    [string]$ExpectedVersion = "0.2.0",
    [string]$ExpectedDataSource = "postgres"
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
        [string]$Method = "GET",
        [int]$ExpectedStatus = 200
    )

    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri $Uri -Method $Method `
            -Headers $Headers -TimeoutSec $TimeoutSeconds
        $statusCode = [int]$response.StatusCode
    } catch {
        if ($null -eq $_.Exception.Response) {
            throw
        }
        $response = $_.Exception.Response
        $statusCode = [int]$response.StatusCode
    }
    if ($statusCode -ne $ExpectedStatus) {
        throw "$Label returned HTTP $statusCode; expected $ExpectedStatus."
    }
    Write-Host "PASS $Label (HTTP $statusCode)"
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

$healthBody = $health.Content | ConvertFrom-Json
if (
    $healthBody.status -ne "ok" -or
    $healthBody.version -ne $ExpectedVersion -or
    $healthBody.data_source -ne $ExpectedDataSource
) {
    throw "Backend health contract mismatch."
}

Invoke-Check "backend /api/v1/health" "$BackendUrl/api/v1/health" | Out-Null
Invoke-Check "backend cafe list" "$BackendUrl/api/v1/cafes" | Out-Null
Invoke-Check "backend vibe filter" `
    "$BackendUrl/api/v1/cafes?vibes=study" | Out-Null
Invoke-Check "backend cafe detail" `
    "$BackendUrl/api/v1/cafes/$KnownSlug" | Out-Null
Invoke-Check "anonymous admin API" "$BackendUrl/api/v1/admin/cafes" `
    -ExpectedStatus 401 | Out-Null
Invoke-Check "frontend home" "$FrontendUrl/" | Out-Null
Invoke-Check "frontend direct detail route" `
    "$FrontendUrl/cafes/$KnownSlug" | Out-Null
Invoke-Check "frontend direct admin login route" `
    "$FrontendUrl/admin/login" | Out-Null

$cors = Invoke-Check "production CORS preflight" "$BackendUrl/api/v1/cafes" `
    -Method "OPTIONS" `
    -Headers @{
        Origin = $FrontendUrl
        "Access-Control-Request-Method" = "GET"
    }
if ($cors.Headers["Access-Control-Allow-Origin"] -ne $FrontendUrl) {
    throw "CORS origin mismatch."
}

$corsGet = Invoke-Check "production CORS GET" "$BackendUrl/api/v1/cafes" `
    -Headers @{ Origin = $FrontendUrl }
if ($corsGet.Headers["Access-Control-Allow-Origin"] -ne $FrontendUrl) {
    throw "CORS GET origin mismatch."
}

$invalidCors = Invoke-Check "invalid CORS preflight" `
    "$BackendUrl/api/v1/cafes" `
    -Method "OPTIONS" `
    -ExpectedStatus 400 `
    -Headers @{
        Origin = "https://invalid.example"
        "Access-Control-Request-Method" = "GET"
    }
if ($invalidCors.Headers["Access-Control-Allow-Origin"]) {
    throw "Invalid CORS origin was allowed."
}

Write-Host "PASS production smoke test"

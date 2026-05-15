# Windows health check script
param(
    [string]$BaseUrl = "http://localhost"
)

$ErrorActionPreference = "Stop"
Write-Host "=== Cloud Automation Health Check ===" -ForegroundColor Cyan
Write-Host "Target: $BaseUrl"

$endpoints = @(
    @{ Path = "/health"; Name = "Liveness" },
    @{ Path = "/ready"; Name = "Readiness" },
    @{ Path = "/api/v1/automation/status"; Name = "Automation API" }
)

$failed = $false
foreach ($ep in $endpoints) {
    $url = "$BaseUrl$($ep.Path)"
    Write-Host -NoNewline "Checking $($ep.Name) ($url)... "
    try {
        $response = Invoke-RestMethod -Uri $url -TimeoutSec 10
        Write-Host "OK" -ForegroundColor Green
    }
    catch {
        Write-Host "FAILED" -ForegroundColor Red
        $failed = $true
    }
}

if ($failed) {
    Write-Host "One or more health checks failed." -ForegroundColor Red
    exit 1
}

Write-Host "All health checks passed." -ForegroundColor Green
exit 0

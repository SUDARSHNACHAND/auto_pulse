# ==============================================================================
# AutoPulse – Local Docker / Docker Compose Runner (PowerShell / Windows)
# ==============================================================================
$ErrorActionPreference = 'Stop'

Write-Host '==========================================================' -ForegroundColor Cyan
Write-Host '  AutoPulse - Local Docker Deployment                     ' -ForegroundColor Cyan
Write-Host '==========================================================' -ForegroundColor Cyan

# 1. Check Docker Daemon
Write-Host '`n[1/3] Verifying Docker Engine connection...' -ForegroundColor Yellow
try {
    docker info > $null 2>&1
    Write-Host 'Docker daemon is active.' -ForegroundColor Green
} catch {
    Write-Host '[ERROR] Docker is not running. Please start Docker Desktop and retry.' -ForegroundColor Red
    Exit 1
}

# 2. Build and launch with Docker Compose
Write-Host '`n[2/3] Building and starting AutoPulse container...' -ForegroundColor Yellow
docker-compose up -d --build

# 3. Wait for health check
Write-Host '`n[3/3] Checking container health at http://localhost:5000/health...' -ForegroundColor Yellow
$retries = 15
$healthy = $false

while ($retries -gt 0) {
    try {
        $res = Invoke-RestMethod -Uri 'http://localhost:5000/health' -Method Get -TimeoutSec 2
        if ($res.status -eq 'healthy') {
            $healthy = $true
            break
        }
    } catch {
        # Waiting for container startup
    }
    Start-Sleep -Seconds 2
    $retries--
}

if ($healthy) {
    Write-Host '`n==========================================================' -ForegroundColor Green
    Write-Host '  AutoPulse is LIVE at http://localhost:5000               ' -ForegroundColor Green
    Write-Host '==========================================================' -ForegroundColor Green
} else {
    Write-Host '`nContainer started. View logs with: docker-compose logs -f' -ForegroundColor Yellow
}

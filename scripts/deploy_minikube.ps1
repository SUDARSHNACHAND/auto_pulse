# ==============================================================================
# AutoPulse – Local Minikube Deployment Script (PowerShell / Windows)
# ==============================================================================
$ErrorActionPreference = 'Stop'

Write-Host '==========================================================' -ForegroundColor Cyan
Write-Host '  AutoPulse - Local Minikube Deployment Pipeline          ' -ForegroundColor Cyan
Write-Host '==========================================================' -ForegroundColor Cyan

# 1. Check if minikube CLI is installed
if (-not (Get-Command minikube -ErrorAction SilentlyContinue)) {
    Write-Host '[ERROR] Minikube is not installed or not found in system PATH.' -ForegroundColor Red
    Write-Host 'You can run AutoPulse with Docker Compose instead:' -ForegroundColor Yellow
    Write-Host '  docker-compose up -d --build' -ForegroundColor Green
    Exit 1
}

# 2. Check Minikube status
Write-Host '`n[1/5] Checking Minikube cluster status...' -ForegroundColor Yellow
$status = minikube status --format '{{.Host}}' 2>$null
if ($status -ne 'Running') {
    Write-Host 'Starting Minikube with Docker driver...' -ForegroundColor Gray
    minikube start --driver=docker
} else {
    Write-Host 'Minikube is already active and running.' -ForegroundColor Green
}

# 3. Configure Minikube Docker environment in current session
Write-Host '`n[2/5] Configuring Minikube in-cluster Docker environment...' -ForegroundColor Yellow
& minikube -p minikube docker-env --shell powershell | Invoke-Expression

# 4. Build Docker image directly inside Minikube registry
Write-Host '`n[3/5] Building AutoPulse production Docker image inside Minikube...' -ForegroundColor Yellow
docker build -t autopulse-web:latest .

# 5. Apply Kubernetes Manifests
Write-Host '`n[4/5] Applying Kubernetes manifests...' -ForegroundColor Yellow
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# 6. Wait for deployment rollout
Write-Host '`n[5/5] Awaiting Pod readiness in autopulse namespace...' -ForegroundColor Yellow
kubectl rollout status deployment/autopulse-deployment -n autopulse --timeout=120s

Write-Host '`n==========================================================' -ForegroundColor Green
Write-Host '  AutoPulse Successfully Deployed to Minikube!            ' -ForegroundColor Green
Write-Host '==========================================================' -ForegroundColor Green
Write-Host 'Retrieving service endpoint...' -ForegroundColor Cyan
minikube service autopulse-service -n autopulse --url

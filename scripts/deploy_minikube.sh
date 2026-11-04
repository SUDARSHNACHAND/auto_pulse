#!/usr/bin/env bash
# ==============================================================================
# AutoPulse – Local Minikube Automated Deployment Script
# ==============================================================================
set -e

echo "=== [AutoPulse] Starting Local Minikube Deployment ==="

# 1. Check if Minikube is running
if ! minikube status > /dev/null 2>&1; then
    echo "[1/5] Starting Minikube cluster..."
    minikube start --driver=docker
else
    echo "[1/5] Minikube is already active."
fi

# 2. Point local terminal to Minikube's Docker daemon
echo "[2/5] Configuring Minikube in-cluster Docker environment..."
eval $(minikube docker-env)

# 3. Build Docker container directly into Minikube registry
echo "[3/5] Building AutoPulse production Docker image..."
docker build -t autopulse-web:latest .

# 4. Apply Kubernetes Manifests
echo "[4/5] Deploying Kubernetes resources..."
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# 5. Wait for Pod to become ready
echo "[5/5] Awaiting Pod readiness..."
kubectl rollout status deployment/autopulse-deployment -n autopulse --timeout=120s

echo ""
echo "=== [AutoPulse] Deployment Successful! ==="
echo "Access AutoPulse via Minikube service URL:"
minikube service autopulse-service -n autopulse --url


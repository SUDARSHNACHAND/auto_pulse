# AutoPulse – Vehicle Health Monitoring System

![AutoPulse Logo](app/static/images/logo.svg)

[![Live Interactive Preview](https://img.shields.io/badge/Live_Preview-GitHub_Pages-1687FF?style=for-the-badge&logo=github)](https://sudarshnachand.github.io/auto_pulse/)
[![Open in GitHub Codespaces](https://img.shields.io/badge/Full_Backend-GitHub_Codespaces-24292F?style=for-the-badge&logo=githubcodespaces)](https://codespaces.new/SUDARSHNACHAND/auto_pulse)
[![CI/CD Pipeline](https://github.com/SUDARSHNACHAND/auto_pulse/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/SUDARSHNACHAND/auto_pulse/actions/workflows/ci-cd.yml)
[![Docker Hub](https://img.shields.io/badge/Docker_Hub-sudarshnachand%2Fautopulse--web-2496ED?logo=docker&logoColor=white)](https://hub.docker.com/r/sudarshnachand/autopulse-web)

**AutoPulse** is a full-stack automotive fleet and vehicle health monitoring web app built with Flask, Socket.IO, SQLite, Docker, GitHub Actions, and Kubernetes. It lets you manage multiple cars, stream live simulated telemetry (or connect an OBD-II adapter), inspect fault codes and tire pressure in real time, schedule maintenance, and view analytics.

> **Watch Live Instantly on GitHub**:
> - **Instant UI Preview (GitHub Pages)**: [`https://sudarshnachand.github.io/auto_pulse/`](https://sudarshnachand.github.io/auto_pulse/) — Interactive browser preview with simulated live telemetry, vehicle switching, Chart.js stream, and interactive TPMS fault testing.
> - **Full Flask + Socket.IO Backend (GitHub Codespaces)**: [`https://codespaces.new/SUDARSHNACHAND/auto_pulse`](https://codespaces.new/SUDARSHNACHAND/auto_pulse) — Boots the complete Python backend automatically on port `5000`.

---

## 1. Screenshots of the Deployed App & CI/CD

### Live Vehicle Health Dashboard
Real-time telemetry streaming (`Flask-SocketIO`), fleet KPIs, rolling engine Temp & RPM chart, and horizontal top-view **Tire Pressure (TPMS)** monitor:

![AutoPulse Deployed Dashboard](docs/screenshots/dashboard.jpg)

### GitHub Actions CI/CD Pipeline
Automated pipeline running **Pytest**, **Docker multi-stage build + `/health` smoke test + Docker Hub push**, and **Kubernetes manifest validation (`kubeconform`)**:

![GitHub Actions CI/CD Pipeline](docs/screenshots/github-actions.jpg)

### Docker Hub Published Image
Verified production image published automatically to [`sudarshnachand/autopulse-web`](https://hub.docker.com/r/sudarshnachand/autopulse-web) (`latest` and `sha-<commit>` tags):

![Docker Hub Repository](docs/screenshots/docker-hub.jpg)

---

## 2. How the Project Works (Simple Overview)

```mermaid
flowchart LR
    A["Physics Simulator / OBD-II Adapter"] --> B["Flask + Socket.IO Backend"]
    B --> C["Alert Engine & SQLite DB"]
    B --> D["Live Web UI (Charts + TPMS)"]
    E["Git Push -> GitHub Actions"] --> F["Pytest + Docker Smoke Test"]
    F --> G["Docker Hub -> Local Docker / Minikube"]
```

1. **Multi-Vehicle Garage**: Preloads 4 vehicles (**BMW M2 Coupe**, **BMW M4 Competition xDrive**, **MINI Cooper S**, **BMW M5 Sedan PHEV**). Each car has isolated telemetry, alerts, fuel records, diagnostics, and maintenance history.
2. **Telemetry Engine**: A background thread updates speed, RPM, engine/coolant temp, battery voltage, fuel level, and all 4 tire pressures every `1.5s` and broadcasts live updates over WebSockets (`app/telemetry/simulator.py`).
3. **Diagnostics, Alerts & Maintenance**: Evaluates thresholds with cooldown anti-spam rules (`app/services/alert_engine.py`), supports simulated ECU fault injections (overheating, low voltage, misfire, low rear-right tire pressure), and tracks Condition Based Service (CBS) schedules.
4. **CI/CD & Local Deployment**: Pushing code to GitHub triggers `.github/workflows/ci-cd.yml` to run all 23 tests, verify the Docker container `/health` endpoint, push the image to Docker Hub, and validate the Kubernetes manifests in `k8s/`.

---

## 3. Quick Start (No Cloud Needed)

### Option A: Pull & Run the Published Docker Hub Image
```bash
docker pull sudarshnachand/autopulse-web:latest
docker run -d -p 5000:5000 --name autopulse sudarshnachand/autopulse-web:latest
```
Open **`http://localhost:5000`**.

### Option B: Run Locally with Docker Compose
```bash
docker-compose up -d --build
```
Open **`http://localhost:5000`**. Stop anytime with `docker-compose down`.

### Option C: Deploy on Local Kubernetes / Minikube
```powershell
# Deploy all manifests (Namespace, ConfigMap, Secret, Deployment, Service)
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Optional: point deployment to the published Docker Hub image
kubectl set image deployment/autopulse-deployment autopulse-web=sudarshnachand/autopulse-web:latest -n autopulse

# Access locally
kubectl port-forward svc/autopulse-service 5001:5000 -n autopulse
```
Open **`http://localhost:5001`** *(or run `.\scripts\deploy_minikube.ps1` / `./scripts/deploy_minikube.sh` for Minikube).*

### Option D: Run Locally with Python
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```
Open **`http://localhost:5000`**.

### Demo Login Credentials
| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin` | `Admin@2026` |
| **Driver** | `driver` | `Driver@2026` |

---

## 4. GitHub Actions CI/CD Configuration

The workflow in [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) runs on `push`, `pull_request`, or manual `workflow_dispatch`:

1. **`test`**: Installs Python 3.11 dependencies and runs `python -m pytest -v --tb=short`.
2. **`build-and-push`**: Builds the multi-stage [`Dockerfile`](Dockerfile), runs a live container `/health` smoke test, and pushes `latest` + `sha-<commit>` tags to Docker Hub when secrets are configured.
3. **`k8s-validate`**: Validates all YAML files in [`k8s/`](k8s/) using `ghcr.io/yannh/kubeconform:v0.6.7-alpine` in `-strict` mode (Kubernetes `1.28.0`).

**Required GitHub Repository Secrets** (*Settings &rarr; Secrets and variables &rarr; Actions*):
- `DOCKERHUB_USERNAME` – Your Docker Hub username (e.g., `sudarshnachand`)
- `DOCKERHUB_TOKEN` – Docker Hub Personal Access Token (**Read & Write**)

---

## 5. Project Structure

```text
auto_pulse/
├── app/
│   ├── models/                     # SQLAlchemy DB schema (Users, Vehicles, Telemetry, Alerts, Maintenance)
│   ├── routes/                     # Web views & REST API endpoints (/health, /api/*)
│   ├── services/                   # Garage seeding, cooldown alert engine, maintenance & analytics
│   ├── telemetry/                  # Physics simulation engine, Socket.IO rooms & ELM327 OBD-II driver
│   ├── templates/                  # Dark-theme automotive Bootstrap UI templates
│   └── static/                     # Custom CSS, Chart.js controllers, Socket.IO client & car imagery
├── docs/screenshots/               # Screenshots of deployed UI, GitHub Actions & Docker Hub
├── k8s/                            # Kubernetes Namespace, ConfigMap, Secret, Deployment, Service & Ingress
├── scripts/                        # deploy_docker.ps1, deploy_minikube.ps1/.sh & seed_data.py
├── tests/                          # 23 Pytest test cases
├── .github/workflows/ci-cd.yml     # GitHub Actions CI/CD pipeline
├── Dockerfile                      # Non-root multi-stage Gunicorn container
├── docker-compose.yml              # Local container setup with persistent SQLite volume
├── requirements.txt                # Python dependencies
├── run.py                          # Local Flask-SocketIO development runner
└── wsgi.py                         # Production Gunicorn WSGI entrypoint
```

---

## 6. Tech Stack & Testing

- **Backend**: Python 3.11, Flask, Flask-SQLAlchemy, Flask-SocketIO (`simple-websocket`), Gunicorn (`gthread`), SQLite
- **Frontend**: Bootstrap 5, Chart.js, Socket.IO Client, custom dark automotive CSS + inline SVG TPMS
- **DevOps**: Docker, Docker Compose, GitHub Actions, Docker Hub, Kubernetes / Minikube (`kubeconform`)
- **Run Tests**:
  ```bash
  python -m pytest -v
  ```

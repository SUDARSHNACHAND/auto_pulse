# AutoPulse – Vehicle Health Monitoring System

![AutoPulse Logo](app/static/images/logo.svg)

**AutoPulse** is a real-time automotive fleet and vehicle health monitoring platform built with **Flask**, **Socket.IO**, **SQLite**, **Docker**, and **Kubernetes**. It streams live vehicle telemetry (speed, RPM, engine/coolant temp, 12V/HV battery, fuel, and 4-wheel tire pressure) with instant fault injection, Condition Based Service maintenance tracking, and multi-vehicle isolation.

---

## Live Deployed Preview

![AutoPulse Live Vehicle Health Dashboard](docs/screenshots/dashboard.jpg)

### Watch It Live in Seconds
Pull and run the pre-built container locally, then open **`http://localhost:5000`**:

```bash
docker run -d -p 5000:5000 --name autopulse sudarshnachand/autopulse-web:latest
```

**Demo Credentials**: **Admin** `admin` / `Admin@2026` &nbsp;|&nbsp; **Driver** `driver` / `Driver@2026`

---

## Preloaded Multi-Vehicle Garage

| BMW M2 Coupe | BMW M4 Competition xDrive | MINI Cooper S | BMW M5 Sedan (PHEV) |
| :---: | :---: | :---: | :---: |
| <img src="app/static/images/vehicles/bmw-m2.jpg" width="180" alt="BMW M2 Coupe" /> | <img src="app/static/images/vehicles/bmw-m4.jpg" width="180" alt="BMW M4 Competition" /> | <img src="app/static/images/vehicles/mini-cooper-s.jpg" width="180" alt="MINI Cooper S" /> | <img src="app/static/images/vehicles/bmw-m5.jpg" width="180" alt="BMW M5 Sedan PHEV" /> |
| 3.0L TwinPower Turbo I6 (S58) | 3.0L High-Output Turbo I6 (S58) | 2.0L TwinPower Turbo (B48) | 4.4L V8 + eDrive Hybrid (S68) |

---

## Key Capabilities & How It Works

```mermaid
flowchart LR
    A["Physics Simulator / OBD-II Adapter"] --> B["Flask + Socket.IO Engine"]
    B --> C["Alert Engine & SQLite DB"]
    B --> D["Live Web UI (Charts + Aerial TPMS)"]
```

- **Live WebSocket Telemetry**: Independent vehicle streams (`Flask-SocketIO`) update speed, RPM, thermal sensors, battery voltage, fuel flow, and TPMS pressure every `1.5s`.
- **Aerial Top-View TPMS Monitor**: Live 4-wheel readout with dynamic red wheel highlight, pulsing warning halo, and header alert banner (`Low pressure on rear right tire`) on threshold breach (`< 28.0 PSI`).
- **Diagnostics & Fault Injection**: Inspect SAE J1979 DTC codes and inject simulated faults (Overheat `P0217`, Low Voltage `P0562`, Misfire `P0300`, Low Tire `C0077`) to watch alerts trigger live.
- **Maintenance, Analytics & RBAC**: Track oil/brake/tire schedules, export telemetry CSV reports, view Chart.js trends, and manage fleet users (`admin`, `driver`).

---

## Other Ways to Run Locally

### 1. Docker Compose
```bash
docker-compose up -d --build
```
Open **`http://localhost:5000`**. Stop with `docker-compose down`.

### 2. Local Kubernetes / Minikube
```powershell
kubectl apply -f k8s/namespace.yaml -f k8s/configmap.yaml -f k8s/secret.yaml -f k8s/deployment.yaml -f k8s/service.yaml
kubectl set image deployment/autopulse-deployment autopulse-web=sudarshnachand/autopulse-web:latest -n autopulse
kubectl port-forward svc/autopulse-service 5001:5000 -n autopulse
```
Open **`http://localhost:5001`** *(or run `.\scripts\deploy_minikube.ps1` / `./scripts/deploy_minikube.sh` for Minikube)*.

### 3. Local Python
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```
Run the automated test suite anytime with `python -m pytest -v`.

---

## Project Structure

```text
auto_pulse/
├── app/
│   ├── models/                     # SQLAlchemy schema (Vehicles, Telemetry, Diagnostics, Maintenance, Alerts)
│   ├── routes/                     # Web UI views & REST API (/health, /api/*)
│   ├── services/                   # Garage seeding, cooldown alert engine, maintenance & analytics
│   ├── telemetry/                  # Physics simulator, Socket.IO rooms & ELM327 OBD-II architecture
│   ├── templates/                  # Dark automotive Bootstrap UI templates
│   └── static/                     # CSS, Chart.js controllers, Socket.IO client & car imagery
├── docs/screenshots/               # Deployed application UI screenshots
├── k8s/                            # Kubernetes Deployment, Service, ConfigMap, Secret & Ingress
├── scripts/                        # Docker/Minikube deployment scripts & DB seeder
├── tests/                          # 23 Pytest test cases
├── .github/workflows/ci-cd.yml     # Automated CI/CD (Pytest, Docker smoke test, Docker Hub, Kubeconform)
├── Dockerfile                      # Multi-stage non-root Gunicorn production container
├── docker-compose.yml              # Local container composition with persistent volume
└── wsgi.py                         # Production Gunicorn WSGI entrypoint
```

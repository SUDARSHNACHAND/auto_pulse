# AutoPulse – Vehicle Health Monitoring System

![AutoPulse Platform Banner](/app/static/images/logo.svg)

**AutoPulse** is a premium, full-stack automotive web application and telemetry monitoring platform inspired by modern BMW M performance interfaces. It delivers multi-vehicle garage management, real-time WebSocket telemetry, ECU diagnostic trouble code (DTC) inspection, Condition Based Service (CBS) tracking, intelligent cooldown-managed alerting, and full-featured fleet administration.

---

## 1. Key Features

- **Multi-Vehicle Automotive Garage**: Preloaded with 4 iconic vehicles:
  1. **BMW M2 Coupe (G87)** – 3.0L TwinPower Turbo Inline-6 (S58, 453 hp)
  2. **BMW M4 Competition xDrive (G82)** – 3.0L High-Output TwinPower Turbo (S58, 503 hp)
  3. **MINI Cooper S (F66)** – 2.0L TwinPower Turbo 4-Cylinder (B48, 201 hp)
  4. **BMW M5 Sedan (G90)** – 4.4L TwinTurbo V8 + eDrive Electric Motor PHEV (S68, 717 hp)
- **Live Vehicle Telemetry**: Real-time bidirectional streaming via **Flask-SocketIO / WebSockets** with vehicle-isolated rooms (`vehicle_{id}`).
- **Dual-Mode Architecture**:
  - **Simulation Mode**: High-fidelity physics simulation modeling RPM, speed, thermal inertia, fuel flow, and tire pressures.
  - **Real Vehicle Mode**: Extensible OBD-II hardware driver interface compatible with standard ELM327 Bluetooth/USB adapters and CAN gateways.
- **Diagnostics & ECU Memory**: Read and clear SAE J1979 Diagnostic Trouble Codes (DTCs), inspect MIL status, and simulate ECU fault injection (overheating, low voltage, misfires).
- **Battery & Hybrid Monitoring**: 12V auxiliary starting circuit metrics alongside high-voltage 350V traction battery state-of-charge (SoC) for the BMW M5 PHEV.
- **Maintenance Management**: Condition Based Service (CBS) tracking, scheduled oil changes, brake wear, tire rotations, and service cost calculations with full CRUD.
- **Intelligent Alert Center**: Real-time threshold breach notifications with state management and anti-spam notification cooldowns.
- **Analytics & Reporting**: Interactive Chart.js time-series visualizations, multi-vehicle comparative metrics, and downloadable CSV audit reports.
- **Admin Dashboard & RBAC**: Role-based access control (`admin`, `technician`, `driver`), user account provisioning, system daemon monitoring, and activity audit logging.
- **Enterprise DevOps Pipeline**: Multi-stage production `Dockerfile`, `docker-compose.yml`, automated `pytest` test suite, GitHub Actions CI/CD with Docker Hub push, and Minikube Kubernetes deployment manifests.

---

## 2. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, Chart.js, Socket.IO Client, Bootstrap Icons |
| **Backend** | Python 3, Flask, Flask-SQLAlchemy, Flask-SocketIO, Gunicorn, Werkzeug |
| **Database** | SQLite / SQLAlchemy ORM (Normalized 8-table relational schema) |
| **Testing** | Pytest, Pytest-Flask test client |
| **Containerization** | Docker (Multi-stage build), Docker Compose |
| **CI/CD** | GitHub Actions |
| **Image Registry** | Docker Hub |
| **Orchestration** | Minikube / Kubernetes (Deployments, Services, ConfigMaps, Secrets, Ingress) |

---

## 3. Project Directory Structure

```text
autopulse/
├── app/
│   ├── __init__.py                 # Application factory & Socket.IO init
│   ├── config.py                   # Environment configuration (Dev, Test, Prod)
│   ├── models/                     # SQLAlchemy Models (User, Vehicle, Telemetry, etc.)
│   ├── routes/                     # REST API & Web View Blueprints (17 Pages)
│   ├── services/                   # Business logic (Vehicle, Maintenance, Alerts, Analytics)
│   ├── telemetry/                  # Telemetry engine, physics simulation & OBD-II drivers
│   ├── templates/                  # 17 responsive Jinja2 HTML templates
│   └── static/                     # CSS design system, JS controllers & vehicle SVG graphics
├── tests/                          # 23 automated Pytest test cases
├── k8s/                            # Production Kubernetes manifests
├── scripts/                        # Minikube deployment & DB seed scripts
├── .github/workflows/ci-cd.yml     # Automated CI/CD testing & Docker Hub publishing
├── Dockerfile                      # Multi-stage container definition
├── docker-compose.yml              # Local container orchestration
├── requirements.txt                # Python dependencies
└── run.py                          # Local server entrypoint
```

---

## 4. Quick Start (Local Development)

### Prerequisites
- Python 3.10+
- pip

### Setup Instructions
1. **Clone the repository and enter directory**:
   ```bash
   git clone <repo-url>
   cd autopulse
   ```

2. **Create and activate a Python virtual environment**:
   ```bash
   python -m venv .venv
   # On Windows:
   .\.venv\Scripts\activate
   # On Linux/macOS:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch AutoPulse**:
   ```bash
   python run.py
   ```
   Open your browser at: **`http://localhost:5000`**

### Preloaded Credentials
| Role | Username | Password |
| :--- | :--- | :--- |
| **Administrator** | `admin` | `Admin@2026` |
| **Fleet Driver** | `driver` | `Driver@2026` |

---

## 5. Automated Testing

AutoPulse includes a 23-test automated test suite covering authentication, garage CRUD, multi-vehicle stream isolation, physics simulation, diagnostic trouble codes, and REST APIs:

```bash
pytest -v
```

Expected output:
```text
======================= 23 passed in 2.25s =======================
```

---

## 6. Docker Containerization

### Run with Docker Compose
```bash
docker-compose up --build -d
```
Access the application at `http://localhost:5000`.

### Manual Docker Build & Run
```bash
# Build the production multi-stage image
docker build -t autopulse-web:latest .

# Run the container
docker run -d -p 5000:5000 --name autopulse-container autopulse-web:latest
```

---

## 7. CI/CD Pipeline (GitHub Actions & Docker Hub)

```mermaid
flowchart LR
    A[Code Push / PR] --> B[GitHub Actions]
    B --> C[Job 1: Pytest Suite]
    C -->|23/23 Pass| D[Job 2: Docker Multi-Stage Build]
    C -->|23/23 Pass| E[Job 3: K8s Manifest Validation]
    D -->|If Secrets Configured| F[Publish to Docker Hub]
    F --> G[Local Minikube / VM Deployment]
    D -->|Local Docker| H[Docker Compose / Runner]
```

AutoPulse includes a production-grade **GitHub Actions CI/CD Pipeline** defined in [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) (triggered on push, pull request, or manual `workflow_dispatch`):

1. **Automated Test Stage (`test`)**:
   - Spawns an isolated `ubuntu-latest` runner with Python 3.11.
   - Installs dependencies from `requirements.txt`.
   - Executes all 23 unit and integration tests via `python -m pytest -v --tb=short`.
   - *If any test fails, the pipeline aborts immediately.*
2. **Build, Smoke Test & Publish Stage (`build-and-push`)**:
   - Builds the production multi-stage Docker container using Buildx and GitHub Actions layer caching (`load: true`).
   - Boots the built container and verifies `http://localhost:5000/health` returns HTTP 200 before publishing.
   - On pushes to `main`/`master` (or manual dispatch) with Docker Hub secrets configured, pushes:
     - `username/autopulse-web:sha-<commit>`
     - `username/autopulse-web:latest`
3. **Kubernetes Validation Stage (`k8s-validate`)**:
   - Validates all Kubernetes YAML specifications in `k8s/` using `ghcr.io/yannh/kubeconform:v0.6.7-alpine` in `-strict` mode against Kubernetes 1.28.0 schemas.

### Configuring Docker Hub Secrets in GitHub
To enable automatic image publishing to Docker Hub:
1. Log in to [Docker Hub](https://hub.docker.com/) and go to **Account Settings → Security → Personal Access Tokens**.
2. Generate a new token with **Read & Write** permissions (e.g., named `github-actions-autopulse`).
3. In your GitHub repository, navigate to **Settings → Secrets and variables → Actions → New repository secret**:
   - `DOCKERHUB_USERNAME`: Your Docker Hub username.
   - `DOCKERHUB_TOKEN`: Your generated Personal Access Token.

---

## 8. Local Deployment (Docker Compose & Minikube)

No cloud subscription is needed. You can run AutoPulse locally using either Docker Compose or a local Minikube / VM Kubernetes cluster:

### Option A: Local Docker / Docker Compose
1. Ensure **Docker Desktop** is open and running.
2. Launch with Docker Compose:
   ```powershell
   # Windows PowerShell
   .\scripts\deploy_docker.ps1
   # OR directly:
   docker-compose up -d --build
   ```
   ```bash
   # Linux / macOS
   docker-compose up -d --build
   ```
3. Open [http://localhost:5000](http://localhost:5000) in your browser.
4. Stop containers anytime with:
   ```bash
   docker-compose down
   ```

### Option B: Local Minikube Kubernetes Cluster
1. **Automated Deployment**:
   ```powershell
   # Windows PowerShell
   .\scripts\deploy_minikube.ps1
   ```
   ```bash
   # Linux / macOS
   chmod +x scripts/deploy_minikube.sh
   ./scripts/deploy_minikube.sh
   ```
2. **Manual Step-by-Step Deployment**:
   ```bash
   # 1. Start Minikube with Docker driver
   minikube start --driver=docker

   # 2. Point terminal to Minikube in-cluster Docker daemon
   # On PowerShell:
   & minikube -p minikube docker-env --shell powershell | Invoke-Expression
   # On Bash:
   eval $(minikube docker-env)

   # 3. Build image directly into Minikube
   docker build -t autopulse-web:latest .

   # 4. Apply Kubernetes Manifests
   kubectl apply -f k8s/namespace.yaml
   kubectl apply -f k8s/configmap.yaml
   kubectl apply -f k8s/secret.yaml
   kubectl apply -f k8s/deployment.yaml
   kubectl apply -f k8s/service.yaml

   # 5. Check deployment status
   kubectl rollout status deployment/autopulse-deployment -n autopulse --timeout=120s

   # 6. Retrieve Service URL
   minikube service autopulse-service -n autopulse --url
   ```

---

## 9. REST API Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/auth/login` | Authenticate user & issue session |
| `POST` | `/api/auth/register` | Self-service driver registration |
| `POST` | `/api/auth/logout` | Terminate session |
| `GET` | `/api/vehicles` | List all garage vehicles (with filters) |
| `POST` | `/api/vehicles` | Register new vehicle in garage |
| `GET` | `/api/vehicles/{id}` | Retrieve individual vehicle profile |
| `PUT` | `/api/vehicles/{id}` | Update vehicle specifications |
| `DELETE` | `/api/vehicles/{id}` | Delete vehicle & cascade records |
| `GET` | `/api/vehicles/{id}/telemetry` | Retrieve latest vehicle telemetry snapshot |
| `GET` | `/api/vehicles/{id}/telemetry/history` | Retrieve rolling time-series telemetry |
| `GET` | `/api/vehicles/{id}/diagnostics` | Retrieve active & cleared DTC fault codes |
| `POST` | `/api/vehicles/{id}/diagnostics/clear` | Clear ECU diagnostic trouble codes |
| `GET` | `/api/vehicles/{id}/maintenance` | Retrieve maintenance records & schedules |
| `POST` | `/api/vehicles/{id}/maintenance` | Schedule new service record |
| `GET` | `/api/alerts` | List vehicle-specific alert notifications |
| `PATCH` | `/api/alerts/{id}/acknowledge` | Acknowledge active warning alert |
| `PATCH` | `/api/alerts/{id}/resolve` | Mark alert as resolved |
| `GET` | `/api/analytics/garage` | Garage-wide performance & health metrics |
| `GET` | `/api/analytics/export` | Download audit report as CSV file |
| `GET` | `/health` | Container and load-balancer health check |

---

## 10. License & Credits

Developed as part of the **Elevate Lab Automotive Software Engineering Internship**. Inspired by the BMW M Performance instrument clusters and SAE J1979 OBD-II diagnostic standards.


"""
Generates the standalone static GitHub Pages interactive preview in `_site/`
by reusing AutoPulse CSS, vehicle imagery, Charts.js, and the inline TPMS SVG.
"""

from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "_site"
STATIC_SRC = ROOT / "app" / "static"
DASHBOARD_HTML = ROOT / "app" / "templates" / "dashboard.html"


def extract_tpms_svg() -> str:
    """Extracts the inline `#tpms-svg-model` SVG directly from dashboard.html."""
    content = DASHBOARD_HTML.read_text(encoding="utf-8")
    start_marker = '<svg id="tpms-svg-model"'
    end_marker = "</svg>"
    start_idx = content.find(start_marker)
    if start_idx == -1:
        raise RuntimeError("Could not locate #tpms-svg-model in app/templates/dashboard.html")
    end_idx = content.find(end_marker, start_idx)
    if end_idx == -1:
        raise RuntimeError("Could not locate closing </svg> for #tpms-svg-model")
    return content[start_idx : end_idx + len(end_marker)]


def build_index_html(tpms_svg: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AutoPulse – Live Interactive Preview</title>
  <link rel="icon" type="image/svg+xml" href="static/images/logo.svg">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">

  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">

  <link rel="stylesheet" href="static/css/autopulse.css">
  <link rel="stylesheet" href="static/css/components.css">
  <style>
    .demo-section {{ display: none; }}
    .demo-section.active {{ display: block; }}
    .cursor-pointer {{ cursor: pointer; }}
  </style>
</head>
<body>
  <div class="app-wrapper">
    <!-- LEFT SIDEBAR -->
    <aside class="app-sidebar">
      <div class="sidebar-header">
        <a href="#dashboard" class="sidebar-brand" onclick="DemoApp.switchView('dashboard'); return false;">
          <img src="static/images/logo.svg" alt="AutoPulse Logo" style="height: 38px;">
        </a>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section-title">GARAGE &amp; MONITORING</div>
        <a href="#dashboard" class="sidebar-link active" data-view="dashboard" onclick="DemoApp.switchView('dashboard'); return false;">
          <i class="bi bi-speedometer2"></i> Main Dashboard
        </a>
        <a href="#garage" class="sidebar-link" data-view="garage" onclick="DemoApp.switchView('garage'); return false;">
          <i class="bi bi-grid-fill"></i> My Garage
        </a>

        <div class="nav-section-title">DIAGNOSTICS &amp; HEALTH</div>
        <a href="#diagnostics" class="sidebar-link" data-view="diagnostics" onclick="DemoApp.switchView('diagnostics'); return false;">
          <i class="bi bi-cpu-fill"></i> Diagnostics (DTC)
        </a>
        <a href="#maintenance" class="sidebar-link" data-view="maintenance" onclick="DemoApp.switchView('maintenance'); return false;">
          <i class="bi bi-tools"></i> Maintenance
        </a>

        <div class="nav-section-title">INTELLIGENCE</div>
        <a href="#alerts" class="sidebar-link" data-view="alerts" onclick="DemoApp.switchView('alerts'); return false;">
          <i class="bi bi-bell-fill"></i> Alerts
          <span id="sidebar-alert-badge" class="badge bg-danger rounded-pill ms-auto">0</span>
        </a>

        <div class="nav-section-title">DEPLOYMENT LINKS</div>
        <a href="https://github.com/SUDARSHNACHAND/auto_pulse" target="_blank" rel="noopener" class="sidebar-link">
          <i class="bi bi-github"></i> GitHub Repo
        </a>
        <a href="https://hub.docker.com/r/sudarshnachand/autopulse-web" target="_blank" rel="noopener" class="sidebar-link">
          <i class="bi bi-box-seam"></i> Docker Hub Image
        </a>
      </nav>

      <div class="sidebar-footer">
        <div class="small text-secondary mb-2">
          <i class="bi bi-window-desktop text-primary me-1"></i> Interactive Browser Preview
        </div>
        <a href="https://codespaces.new/SUDARSHNACHAND/auto_pulse" target="_blank" rel="noopener" class="btn btn-sm btn-auto-primary w-100">
          <i class="bi bi-terminal me-1"></i> Launch Full Backend
        </a>
      </div>
    </aside>

    <!-- MAIN CONTENT AREA -->
    <main class="app-main">
      <header class="app-header">
        <div class="header-left">
          <button class="sidebar-toggle-btn" aria-label="Toggle Sidebar" onclick="document.querySelector('.app-sidebar').classList.toggle('show')">
            <i class="bi bi-list"></i>
          </button>

          <!-- VEHICLE SELECTOR DROPDOWN -->
          <div class="dropdown">
            <button class="btn vehicle-selector-btn dropdown-toggle" type="button" data-bs-toggle="dropdown" aria-expanded="false">
              <i class="bi bi-car-front text-primary"></i>
              <span class="fw-semibold" id="header-vehicle-name">BMW M2 Coupe (M-BW 2024)</span>
            </button>
            <ul class="dropdown-menu dropdown-menu-dark shadow border-secondary" id="header-vehicle-menu"></ul>
          </div>

          <span class="mode-badge simulated">
            <i class="bi bi-cpu me-1"></i> INTERACTIVE PREVIEW • SIMULATED
          </span>
        </div>

        <div class="header-right">
          <div class="status-pill connected">
            <span class="status-dot"></span> Live Simulation Active
          </div>

          <div class="dropdown">
            <button class="btn btn-auto-outline position-relative px-3 py-2" type="button" data-bs-toggle="dropdown" aria-expanded="false">
              <i class="bi bi-bell"></i>
              <span id="header-alert-badge" class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger d-none">0</span>
            </button>
            <div class="dropdown-menu dropdown-menu-end notif-dropdown-menu">
              <div class="p-3 border-bottom border-secondary d-flex justify-content-between align-items-center">
                <span class="fw-bold text-white">Notifications &amp; Alerts</span>
                <a href="#alerts" class="text-primary small text-decoration-none" onclick="DemoApp.switchView('alerts'); return false;">View All</a>
              </div>
              <div id="quick-alerts-container"></div>
            </div>
          </div>
        </div>
      </header>

      <div class="app-content">
        <!-- VIEW 1: MAIN DASHBOARD -->
        <section id="view-dashboard" class="demo-section active">
          <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
            <div>
              <h3 class="fw-bold text-white mb-1">Vehicle Health Dashboard</h3>
              <div class="text-secondary small">Live simulated browser preview (1.5s telemetry ticks, isolated per-vehicle streams)</div>
            </div>
            <div class="d-flex flex-wrap align-items-center gap-2">
              <button class="btn btn-sm btn-outline-warning" onclick="DemoApp.injectFault('low_tire')">
                <i class="bi bi-disc me-1"></i> Simulate Low Tire (22 PSI)
              </button>
              <button class="btn btn-sm btn-outline-danger" onclick="DemoApp.injectFault('overheat')">
                <i class="bi bi-thermometer-high me-1"></i> Overheat (P0217)
              </button>
              <button class="btn btn-sm btn-outline-success" onclick="DemoApp.injectFault('clear')">
                <i class="bi bi-arrow-counterclockwise me-1"></i> Reset Faults
              </button>
            </div>
          </div>

          <!-- TOP KPI ROW -->
          <div class="row g-3 mb-4">
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card"><div class="metric-card">
                <div><div class="metric-value-lg">4</div><div class="metric-subtext">Total Garage Vehicles</div></div>
                <div class="metric-icon-box blue"><i class="bi bi-car-front"></i></div>
              </div></div>
            </div>
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card"><div class="metric-card">
                <div><div class="metric-value-lg text-success">4</div><div class="metric-subtext">Active Streams</div></div>
                <div class="metric-icon-box green"><i class="bi bi-activity"></i></div>
              </div></div>
            </div>
            <div class="col-xl-3 col-md-4 col-sm-6">
              <div class="auto-card"><div class="metric-card">
                <div><div class="metric-value-lg text-warning">4</div><div class="metric-subtext">Service Required</div></div>
                <div class="metric-icon-box amber"><i class="bi bi-tools"></i></div>
              </div></div>
            </div>
            <div class="col-xl-2 col-md-6 col-sm-6">
              <div class="auto-card"><div class="metric-card">
                <div><div class="metric-value-lg text-danger" id="kpi-critical-alerts">0</div><div class="metric-subtext">Critical Alerts</div></div>
                <div class="metric-icon-box red"><i class="bi bi-exclamation-octagon"></i></div>
              </div></div>
            </div>
            <div class="col-xl-3 col-md-6 col-sm-12">
              <div class="auto-card">
                <div class="card-m-stripe"></div>
                <div class="metric-card">
                  <div><div class="metric-value-lg text-info">94%</div><div class="metric-subtext">Fleet Health Index</div></div>
                  <div class="metric-icon-box blue"><i class="bi bi-shield-check"></i></div>
                </div>
              </div>
            </div>
          </div>

          <!-- SELECTED VEHICLE BANNER -->
          <div class="auto-card mb-4">
            <div class="row align-items-center">
              <div class="col-lg-4 text-center mb-3 mb-lg-0">
                <div class="overflow-hidden rounded-3 border border-secondary shadow-lg" style="height: 165px; background: #0E131C;">
                  <img id="banner-vehicle-img" src="static/images/vehicles/bmw-m2.jpg" alt="BMW M2 Coupe" style="width: 100%; height: 100%; object-fit: cover;">
                </div>
              </div>
              <div class="col-lg-5">
                <div class="d-flex flex-wrap align-items-center gap-2 mb-2">
                  <h4 class="fw-bold text-white mb-0" id="banner-vehicle-title">BMW M2 Coupe</h4>
                  <span class="badge bg-primary px-3 py-1" id="banner-vehicle-year">2024</span>
                  <span class="mode-badge simulated"><i class="bi bi-cpu"></i> SIMULATION</span>
                </div>
                <p class="text-secondary small mb-3" id="banner-vehicle-specs"></p>
                <div class="d-flex flex-wrap gap-4 small text-secondary">
                  <div><i class="bi bi-speedometer text-primary me-1"></i> Odometer: <span class="text-white fw-bold" id="banner-vehicle-mileage">8420.0 km</span></div>
                  <div><i class="bi bi-heart-pulse text-success me-1"></i> Health: <span class="text-white fw-bold" id="banner-vehicle-health">96%</span></div>
                  <div><i class="bi bi-clock-history text-info me-1"></i> Last Update: <span class="text-white fw-bold" id="telemetry-last-updated">Just now</span></div>
                </div>
              </div>
              <div class="col-lg-3 text-lg-end mt-3 mt-lg-0">
                <button class="btn btn-auto-outline btn-sm me-2" onclick="DemoApp.switchView('garage')">Switch Vehicle</button>
                <button class="btn btn-auto-primary btn-sm" onclick="DemoApp.switchView('diagnostics')">ECU Diagnostics</button>
              </div>
            </div>
          </div>

          <!-- 6 LIVE TELEMETRY METRICS -->
          <div class="row g-3 mb-4">
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card">
                <div class="text-secondary small text-uppercase fw-bold mb-1">Vehicle Speed</div>
                <div class="d-flex align-items-baseline"><span class="metric-value-lg text-primary" id="telemetry-speed">0</span><span class="metric-unit">km/h</span></div>
              </div>
            </div>
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card">
                <div class="text-secondary small text-uppercase fw-bold mb-1">Engine RPM</div>
                <div class="d-flex align-items-baseline"><span class="metric-value-lg text-info" id="telemetry-rpm">750</span><span class="metric-unit">RPM</span></div>
              </div>
            </div>
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card">
                <div class="text-secondary small text-uppercase fw-bold mb-1">Engine Temp</div>
                <div class="d-flex align-items-baseline"><span class="metric-value-lg text-success" id="telemetry-engine-temp">94.0</span><span class="metric-unit">&deg;C</span></div>
              </div>
            </div>
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card">
                <div class="text-secondary small text-uppercase fw-bold mb-1">Coolant Temp</div>
                <div class="d-flex align-items-baseline"><span class="metric-value-lg text-warning" id="telemetry-coolant-temp">90.0</span><span class="metric-unit">&deg;C</span></div>
              </div>
            </div>
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card">
                <div class="text-secondary small text-uppercase fw-bold mb-1" id="battery-card-label">Battery (12V)</div>
                <div class="d-flex align-items-baseline"><span class="metric-value-lg text-white" id="telemetry-battery-voltage">14.40</span><span class="metric-unit">V</span></div>
              </div>
            </div>
            <div class="col-xl-2 col-md-4 col-sm-6">
              <div class="auto-card">
                <div class="text-secondary small text-uppercase fw-bold mb-1">Fuel Level</div>
                <div class="d-flex align-items-baseline"><span class="metric-value-lg text-white" id="telemetry-fuel-level">78.0</span><span class="metric-unit">%</span></div>
              </div>
            </div>
          </div>

          <!-- CHART + TPMS ROW -->
          <div class="row g-4">
            <div class="col-lg-7">
              <div class="auto-card h-100">
                <div class="auto-card-header">
                  <h5 class="auto-card-title"><i class="bi bi-graph-up text-primary"></i> Real-Time Telemetry Stream (Temp &amp; RPM)</h5>
                  <span class="badge bg-dark border border-secondary text-secondary">Rolling 60s Buffer</span>
                </div>
                <div style="height: 300px;">
                  <canvas id="dashboard-live-chart"></canvas>
                </div>
              </div>
            </div>

            <div class="col-lg-5">
              <div class="auto-card h-100 d-flex flex-column justify-content-between">
                <div class="auto-card-header d-flex justify-content-between align-items-center mb-1">
                  <h5 class="auto-card-title mb-0"><i class="bi bi-disc text-primary me-2"></i>Tire Pressure</h5>
                  <div id="tpms-header-alert" class="tpms-header-alert text-success">
                    <i class="bi bi-check-circle-fill me-1"></i> All tires nominal
                  </div>
                </div>

                <div class="tpms-widget-container">
                  <div class="tpms-row tpms-top-stations">
                    <div class="tpms-station lr">
                      <span class="tpms-label">Left Rear</span>
                      <div class="tpms-value-wrap"><span id="telemetry-tire-rl" class="tpms-val text-white">32.1</span><span class="tpms-unit">psi</span></div>
                    </div>
                    <div class="tpms-station lf">
                      <span class="tpms-label">Left Front</span>
                      <div class="tpms-value-wrap"><span id="telemetry-tire-fl" class="tpms-val text-white">32.0</span><span class="tpms-unit">psi</span></div>
                    </div>
                  </div>

                  <div class="tpms-stage-wrap">
                    {tpms_svg}
                  </div>

                  <div class="tpms-row tpms-bottom-stations">
                    <div class="tpms-station rr">
                      <span class="tpms-label">Right Rear</span>
                      <div class="tpms-value-wrap"><span id="telemetry-tire-rr" class="tpms-val text-white">32.1</span><span class="tpms-unit">psi</span></div>
                    </div>
                    <div class="tpms-station rf">
                      <span class="tpms-label">Right Front</span>
                      <div class="tpms-value-wrap"><span id="telemetry-tire-fr" class="tpms-val text-white">32.0</span><span class="tpms-unit">psi</span></div>
                    </div>
                  </div>
                </div>

                <div class="text-center text-muted small mt-2 pt-1 border-top border-secondary border-opacity-10">
                  Direct TPMS Sensors &bull; Target: <span id="tpms-target-psi">32.0</span> psi
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- VIEW 2: MY GARAGE -->
        <section id="view-garage" class="demo-section">
          <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-3">
            <div>
              <h3 class="fw-bold text-white mb-1">My Garage</h3>
              <div class="text-secondary small">Select any vehicle below to isolate its telemetry stream, alerts, and DTC memory</div>
            </div>
            <input type="text" id="demo-garage-search" class="form-control form-auto-control" style="max-width: 280px;" placeholder="Filter model, VIN, or plate..." oninput="DemoApp.renderGarage()">
          </div>
          <div class="row g-4" id="demo-garage-grid"></div>
        </section>

        <!-- VIEW 3: DIAGNOSTICS (DTC) -->
        <section id="view-diagnostics" class="demo-section">
          <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-3">
            <div>
              <h3 class="fw-bold text-white mb-1">ECU Diagnostics &amp; Fault Injection</h3>
              <div class="text-secondary small" id="diag-vehicle-subtitle">Active Vehicle: BMW M2 Coupe</div>
            </div>
            <div class="d-flex flex-wrap gap-2">
              <button class="btn btn-sm btn-outline-warning" onclick="DemoApp.injectFault('low_tire')">Inject Low Tire (22 PSI)</button>
              <button class="btn btn-sm btn-outline-danger" onclick="DemoApp.injectFault('overheat')">Inject Overheat (P0217)</button>
              <button class="btn btn-sm btn-outline-warning" onclick="DemoApp.injectFault('low_battery')">Inject Low Voltage (P0562)</button>
              <button class="btn btn-sm btn-outline-success" onclick="DemoApp.injectFault('clear')">Clear DTCs</button>
            </div>
          </div>
          <div class="auto-card">
            <table class="table-auto">
              <thead>
                <tr><th>DTC Code</th><th>System</th><th>Severity</th><th>Description</th><th>Status</th></tr>
              </thead>
              <tbody id="demo-dtc-body"></tbody>
            </table>
          </div>
        </section>

        <!-- VIEW 4: MAINTENANCE -->
        <section id="view-maintenance" class="demo-section">
          <div class="mb-4">
            <h3 class="fw-bold text-white mb-1">Condition Based Service (CBS) Maintenance</h3>
            <div class="text-secondary small" id="maint-vehicle-subtitle">Service schedule for BMW M2 Coupe</div>
          </div>
          <div class="auto-card">
            <table class="table-auto">
              <thead>
                <tr><th>Category</th><th>Service Item</th><th>Target Odometer</th><th>Est. Cost</th><th>Status</th></tr>
              </thead>
              <tbody id="demo-maint-body"></tbody>
            </table>
          </div>
        </section>

        <!-- VIEW 5: ALERTS -->
        <section id="view-alerts" class="demo-section">
          <div class="mb-4">
            <h3 class="fw-bold text-white mb-1">Alert &amp; Notification Center</h3>
            <div class="text-secondary small">Threshold-based alerts generated dynamically from live telemetry</div>
          </div>
          <div id="demo-alerts-list"></div>
        </section>
      </div>
    </main>
  </div>

  <div id="toast-container" class="toast-container position-fixed bottom-0 end-0 p-3"></div>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
  <script src="static/js/charts.js"></script>
  <script>
    const VEHICLES = [
      {{
        id: 1, make: 'BMW', model: 'M2 Coupe', year: 2024, vin: 'WBS13DM08R8B10201', plate: 'M-BW 2024',
        engine: '3.0L TwinPower Turbo Inline-6 (S58)', transmission: '8-Speed M Steptronic', powertrain: 'petrol',
        mileage: 8420.0, health: 96, img: 'static/images/vehicles/bmw-m2.jpg',
        baseSpeed: 48, baseRpm: 1950, nomTemp: 94.0, nomCoolant: 90.0, nomBatt: 14.4, basePsi: 32.0, fuel: 74.0,
        dtcs: [{{ code: 'P0128', system: 'Powertrain', severity: 'informational', desc: 'Coolant Thermostat Regulating Temperature Nominal', status: 'active' }}],
        maint: [
          {{ cat: 'Oil', title: '10,000 km BMW Longlife-04 Oil Change', odo: '10,000 km', cost: '$280', status: 'scheduled' }},
          {{ cat: 'Inspection', title: 'BMW M-Condition Based Service (CBS)', odo: '5,000 km', cost: '$150', status: 'completed' }}
        ]
      }},
      {{
        id: 2, make: 'BMW', model: 'M4 Competition xDrive', year: 2024, vin: 'WBS43AZ02RCF88320', plate: 'M-PR 4040',
        engine: '3.0L TwinPower Turbo Inline-6 (S58 High-Output)', transmission: '8-Speed M Steptronic with Drivelogic', powertrain: 'petrol',
        mileage: 14850.0, health: 92, img: 'static/images/vehicles/bmw-m4.jpg',
        baseSpeed: 64, baseRpm: 2450, nomTemp: 96.0, nomCoolant: 92.0, nomBatt: 14.6, basePsi: 32.5, fuel: 68.5,
        dtcs: [{{ code: 'P0420', system: 'Exhaust', severity: 'warning', desc: 'Catalyst System Efficiency Bank 1 Below Threshold', status: 'active' }}],
        maint: [
          {{ cat: 'Brakes', title: 'M Carbon Ceramic Brake Pad Inspection', odo: '15,000 km', cost: '$450', status: 'scheduled' }},
          {{ cat: 'Oil', title: 'High-Performance Engine Oil Flush', odo: '12,000 km', cost: '$320', status: 'completed' }}
        ]
      }},
      {{
        id: 3, make: 'MINI', model: 'Cooper S', year: 2024, vin: 'WMW31DH04R2E91024', plate: 'OX-CS 2024',
        engine: '2.0L TwinPower Turbo 4-Cylinder (B48)', transmission: '7-Speed Steptronic Dual-Clutch', powertrain: 'petrol',
        mileage: 22300.0, health: 88, img: 'static/images/vehicles/mini-cooper-s.jpg',
        baseSpeed: 38, baseRpm: 1650, nomTemp: 88.5, nomCoolant: 86.0, nomBatt: 14.2, basePsi: 33.0, fuel: 55.2,
        dtcs: [{{ code: 'P0562', system: 'Electrical', severity: 'warning', desc: 'System Voltage Transient Low - Stop/Start Auxiliary Check', status: 'active' }}],
        maint: [
          {{ cat: 'Tires', title: 'Tire Rotation and Balance', odo: '23,000 km', cost: '$95', status: 'scheduled' }},
          {{ cat: 'Coolant', title: 'Coolant Flush & Pressure Test', odo: '18,000 km', cost: '$180', status: 'completed' }}
        ]
      }},
      {{
        id: 4, make: 'BMW', model: 'M5 Sedan (PHEV)', year: 2025, vin: 'WBS83EJ09SCB99142', plate: 'M-HY 5050',
        engine: '4.4L M TwinTurbo V8 + eDrive Electric Motor (S68 PHEV)', transmission: '8-Speed M Steptronic Hybrid', powertrain: 'hybrid',
        mileage: 4150.0, health: 98, img: 'static/images/vehicles/bmw-m5.jpg',
        baseSpeed: 54, baseRpm: 1350, nomTemp: 91.0, nomCoolant: 88.5, nomBatt: 14.5, basePsi: 34.0, fuel: 84.0,
        dtcs: [],
        maint: [
          {{ cat: 'Battery', title: 'High-Voltage Traction Battery Cell Balancing Check', odo: '5,000 km', cost: '$220', status: 'scheduled' }},
          {{ cat: 'Inspection', title: 'Pre-Delivery High-Voltage Safety Inspection', odo: '500 km', cost: '$0', status: 'completed' }}
        ]
      }}
    ];

    const DemoApp = {{
      selectedId: 1,
      states: {{}},
      alerts: [],

      init() {{
        VEHICLES.forEach(v => {{
          this.states[v.id] = {{
            speed: v.baseSpeed, rpm: v.baseRpm, temp: v.nomTemp, coolant: v.nomCoolant,
            batt: v.nomBatt, fuel: v.fuel,
            fl: v.basePsi, fr: v.basePsi, rl: v.basePsi, rr: v.basePsi,
            faultLowTire: false, faultOverheat: false, faultLowBatt: false,
            history: []
          }};
        }});
        this.renderHeaderMenu();
        AutomotiveCharts.initLiveChart('dashboard-live-chart');
        this.selectVehicle(1);
        this.tick();
        setInterval(() => this.tick(), 1500);
      }},

      getActiveVehicle() {{
        return VEHICLES.find(v => v.id === this.selectedId);
      }},

      switchView(viewName) {{
        document.querySelectorAll('.demo-section').forEach(el => el.classList.remove('active'));
        document.getElementById('view-' + viewName)?.classList.add('active');
        document.querySelectorAll('.sidebar-link[data-view]').forEach(el => {{
          el.classList.toggle('active', el.getAttribute('data-view') === viewName);
        }});
        document.querySelector('.app-sidebar')?.classList.remove('show');
        if (viewName === 'garage') this.renderGarage();
        if (viewName === 'diagnostics') this.renderDiagnostics();
        if (viewName === 'maintenance') this.renderMaintenance();
        if (viewName === 'alerts') this.renderAlerts();
      }},

      renderHeaderMenu() {{
        const menu = document.getElementById('header-vehicle-menu');
        menu.innerHTML = `<li class="dropdown-header text-uppercase small text-muted">Garage Vehicles (${{VEHICLES.length}})</li>` +
          VEHICLES.map(v => `
            <li>
              <a class="dropdown-item d-flex align-items-center justify-content-between py-2 ${{v.id === this.selectedId ? 'active' : ''}}"
                 href="#" onclick="DemoApp.selectVehicle(${{v.id}}); return false;">
                <div>
                  <div class="fw-bold">${{v.make}} ${{v.model}}</div>
                  <div class="small text-muted">${{v.engine}} &bull; ${{v.plate}}</div>
                </div>
                <span class="badge bg-secondary ms-3">${{v.health}}%</span>
              </a>
            </li>`).join('');
      }},

      selectVehicle(id) {{
        this.selectedId = id;
        const v = this.getActiveVehicle();
        const st = this.states[id];
        document.getElementById('header-vehicle-name').innerText = `${{v.make}} ${{v.model}} (${{v.plate}})`;
        document.getElementById('banner-vehicle-img').src = v.img;
        document.getElementById('banner-vehicle-title').innerText = `${{v.make}} ${{v.model}}`;
        document.getElementById('banner-vehicle-year').innerText = v.year;
        document.getElementById('banner-vehicle-specs').innerHTML =
          `<strong class="text-white">VIN:</strong> ${{v.vin}} &bull; <strong class="text-white">Plate:</strong> ${{v.plate}} &bull; <strong class="text-white">Engine:</strong> ${{v.engine}} &bull; <strong class="text-white">Transmission:</strong> ${{v.transmission}}`;
        document.getElementById('banner-vehicle-mileage').innerText = `${{v.mileage.toFixed(1)}} km`;
        document.getElementById('banner-vehicle-health').innerText = `${{v.health}}%`;
        document.getElementById('tpms-target-psi').innerText = v.basePsi.toFixed(1);
        document.getElementById('diag-vehicle-subtitle').innerText = `Active Vehicle: ${{v.make}} ${{v.model}} (${{v.vin}})`;
        document.getElementById('maint-vehicle-subtitle').innerText = `Service schedule for ${{v.make}} ${{v.model}}`;

        if (AutomotiveCharts.liveChart && st.history.length > 0) {{
          AutomotiveCharts.liveChart.data.labels = st.history.map(h => h.label);
          AutomotiveCharts.liveChart.data.datasets[0].data = st.history.map(h => h.temp);
          AutomotiveCharts.liveChart.data.datasets[1].data = st.history.map(h => h.rpm / 100);
          AutomotiveCharts.liveChart.update('none');
        }}
        this.renderHeaderMenu();
        this.renderDashboardValues(v, st);
        this.renderGarage();
        this.renderDiagnostics();
        this.renderMaintenance();
        this.renderAlerts();
      }},

      tick() {{
        const nowStr = new Date().toLocaleTimeString().split(' ')[0];
        VEHICLES.forEach(v => {{
          const s = this.states[v.id];
          const delta = (Math.random() - 0.5);
          s.speed = Math.max(0, Math.round(v.baseSpeed + delta * 18));
          s.rpm = Math.max(650, Math.round(v.baseRpm + delta * 900));
          s.temp = s.faultOverheat ? 118.0 : Number((v.nomTemp + delta * 3.0).toFixed(1));
          s.coolant = s.faultOverheat ? 113.5 : Number((v.nomCoolant + delta * 2.0).toFixed(1));
          s.batt = s.faultLowBatt ? 11.20 : Number((v.nomBatt + delta * 0.15).toFixed(2));
          s.fuel = Number(Math.max(8, s.fuel - 0.01).toFixed(1));
          s.fl = Number((v.basePsi + (Math.random() - 0.5) * 0.3).toFixed(1));
          s.fr = Number((v.basePsi + (Math.random() - 0.5) * 0.3).toFixed(1));
          s.rl = Number((v.basePsi + (Math.random() - 0.5) * 0.3).toFixed(1));
          s.rr = s.faultLowTire ? 22.0 : Number((v.basePsi + (Math.random() - 0.5) * 0.3).toFixed(1));
          s.history.push({{ label: nowStr, temp: s.temp, rpm: s.rpm }});
          if (s.history.length > 20) s.history.shift();
        }});

        const active = this.getActiveVehicle();
        const st = this.states[active.id];
        this.renderDashboardValues(active, st);
        AutomotiveCharts.pushLivePoint({{ engine_temp: st.temp, rpm: st.rpm }});
      }},

      renderDashboardValues(v, s) {{
        document.getElementById('telemetry-speed').innerText = s.speed;
        document.getElementById('telemetry-rpm').innerText = s.rpm;
        const tempEl = document.getElementById('telemetry-engine-temp');
        tempEl.innerText = s.temp.toFixed(1);
        tempEl.className = `metric-value-lg ${{s.temp >= 110 ? 'text-danger' : 'text-success'}}`;
        document.getElementById('telemetry-coolant-temp').innerText = s.coolant.toFixed(1);
        const battEl = document.getElementById('telemetry-battery-voltage');
        battEl.innerText = s.batt.toFixed(2);
        battEl.className = `metric-value-lg ${{s.batt < 11.8 ? 'text-warning' : 'text-white'}}`;
        document.getElementById('telemetry-fuel-level').innerText = s.fuel.toFixed(1);
        document.getElementById('telemetry-last-updated').innerText = new Date().toLocaleTimeString();

        const tires = [
          {{ id: 'telemetry-tire-rl', halo: 'svg-halo-lr', wheel: 'wheel-lr-graphic', val: s.rl, name: 'rear left' }},
          {{ id: 'telemetry-tire-fl', halo: 'svg-halo-lf', wheel: 'wheel-lf-graphic', val: s.fl, name: 'front left' }},
          {{ id: 'telemetry-tire-rr', halo: 'svg-halo-rr', wheel: 'wheel-rr-graphic', val: s.rr, name: 'rear right' }},
          {{ id: 'telemetry-tire-fr', halo: 'svg-halo-rf', wheel: 'wheel-rf-graphic', val: s.fr, name: 'front right' }}
        ];
        let low = [];
        tires.forEach(t => {{
          const valEl = document.getElementById(t.id);
          const haloEl = document.getElementById(t.halo);
          const wheelEl = document.getElementById(t.wheel);
          const isLow = t.val < 28.0;
          valEl.innerText = t.val.toFixed(1);
          valEl.classList.toggle('text-danger', isLow);
          valEl.classList.toggle('text-white', !isLow);
          haloEl?.classList.toggle('active', isLow);
          wheelEl?.classList.toggle('low-pressure', isLow);
          if (isLow) low.push(t.name);
        }});
        const hdr = document.getElementById('tpms-header-alert');
        if (low.length) {{
          hdr.className = 'tpms-header-alert text-warning';
          hdr.innerHTML = `<i class="bi bi-exclamation-triangle-fill text-warning me-1"></i> Low pressure on ${{low.join(', ')}} tire`;
        }} else {{
          hdr.className = 'tpms-header-alert text-success';
          hdr.innerHTML = `<i class="bi bi-check-circle-fill me-1"></i> All tires nominal`;
        }}
      }},

      injectFault(type) {{
        const v = this.getActiveVehicle();
        const s = this.states[v.id];
        if (type === 'low_tire') {{
          s.faultLowTire = true;
          this.pushAlert(v, 'warning', 'Low Tire Pressure (TPMS)', 'Rear right tire pressure dropped to 22.0 PSI.');
          if (!v.dtcs.some(d => d.code === 'C0077')) {{
            v.dtcs.unshift({{ code: 'C0077', system: 'Chassis', severity: 'warning', desc: 'Low Tire Pressure Detected - Right Rear (22 PSI)', status: 'active' }});
          }}
        }} else if (type === 'overheat') {{
          s.faultOverheat = true;
          this.pushAlert(v, 'critical', 'Engine Overheating (P0217)', 'Engine temperature exceeded 115°C safety threshold.');
          if (!v.dtcs.some(d => d.code === 'P0217')) {{
            v.dtcs.unshift({{ code: 'P0217', system: 'Powertrain', severity: 'critical', desc: 'Engine Coolant Over-Temperature Condition', status: 'active' }});
          }}
        }} else if (type === 'low_battery') {{
          s.faultLowBatt = true;
          this.pushAlert(v, 'warning', 'Low 12V System Voltage (P0562)', 'Auxiliary 12V battery voltage dropped to 11.20V.');
          if (!v.dtcs.some(d => d.code === 'P0562')) {{
            v.dtcs.unshift({{ code: 'P0562', system: 'Electrical', severity: 'warning', desc: 'System Voltage Low (11.20V)', status: 'active' }});
          }}
        }} else {{
          s.faultLowTire = false;
          s.faultOverheat = false;
          s.faultLowBatt = false;
          v.dtcs = [];
          this.alerts = this.alerts.filter(a => a.vehicleId !== v.id);
        }}
        this.tick();
        this.renderDiagnostics();
        this.renderAlerts();
      }},

      pushAlert(v, priority, title, message) {{
        this.alerts.unshift({{
          id: Date.now(), vehicleId: v.id, vehicleName: `${{v.make}} ${{v.model}}`,
          priority, title, message, time: new Date().toLocaleTimeString(), status: 'active'
        }});
      }},

      renderGarage() {{
        const q = (document.getElementById('demo-garage-search')?.value || '').toLowerCase();
        const grid = document.getElementById('demo-garage-grid');
        if (!grid) return;
        const filtered = VEHICLES.filter(v => `${{v.make}} ${{v.model}} ${{v.vin}} ${{v.plate}}`.toLowerCase().includes(q));
        grid.innerHTML = filtered.map(v => `
          <div class="col-xl-3 col-lg-4 col-md-6">
            <div class="garage-vehicle-card ${{v.id === this.selectedId ? 'selected-card' : ''}}">
              <div class="card-m-stripe"></div>
              <div class="vehicle-img-preview cursor-pointer" onclick="DemoApp.selectVehicle(${{v.id}}); DemoApp.switchView('dashboard');">
                <img src="${{v.img}}" alt="${{v.model}}" loading="lazy">
              </div>
              <div class="vehicle-card-body">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <div>
                    <h5 class="fw-bold text-white mb-0">${{v.make}} ${{v.model}}</h5>
                    <span class="text-secondary small">${{v.year}} &bull; ${{v.transmission}}</span>
                  </div>
                  <span class="status-pill connected"><span class="status-dot"></span> connected</span>
                </div>
                <div class="p-2 rounded bg-dark border border-secondary mb-3 small">
                  <div class="d-flex justify-content-between mb-1"><span class="text-secondary">VIN:</span><span class="text-white font-monospace">${{v.vin}}</span></div>
                  <div class="d-flex justify-content-between mb-1"><span class="text-secondary">Plate:</span><span class="text-white fw-bold">${{v.plate}}</span></div>
                  <div class="d-flex justify-content-between"><span class="text-secondary">Powertrain:</span><span class="text-white text-capitalize">${{v.powertrain}}</span></div>
                </div>
                <button class="btn btn-sm btn-auto-primary w-100" onclick="DemoApp.selectVehicle(${{v.id}}); DemoApp.switchView('dashboard');">
                  ${{v.id === this.selectedId ? '<i class="bi bi-check2-circle me-1"></i> Active on Dashboard' : '<i class="bi bi-arrow-right-circle me-1"></i> Monitor Vehicle'}}
                </button>
              </div>
            </div>
          </div>`).join('');
      }},

      renderDiagnostics() {{
        const v = this.getActiveVehicle();
        const body = document.getElementById('demo-dtc-body');
        if (!body) return;
        body.innerHTML = v.dtcs.length ? v.dtcs.map(d => `
          <tr>
            <td class="font-monospace fw-bold text-white">${{d.code}}</td>
            <td>${{d.system}}</td>
            <td><span class="badge bg-${{d.severity === 'critical' ? 'danger' : (d.severity === 'warning' ? 'warning text-dark' : 'info text-dark')}}">${{d.severity.toUpperCase()}}</span></td>
            <td>${{d.desc}}</td>
            <td><span class="badge bg-secondary">${{d.status}}</span></td>
          </tr>`).join('') : '<tr><td colspan="5" class="text-center text-muted py-4">No Diagnostic Trouble Codes stored for this vehicle.</td></tr>';
      }},

      renderMaintenance() {{
        const v = this.getActiveVehicle();
        const body = document.getElementById('demo-maint-body');
        if (!body) return;
        body.innerHTML = v.maint.map(m => `
          <tr>
            <td class="fw-bold text-primary">${{m.cat}}</td>
            <td class="text-white">${{m.title}}</td>
            <td>${{m.odo}}</td>
            <td>${{m.cost}}</td>
            <td><span class="badge bg-${{m.status === 'completed' ? 'success' : 'warning text-dark'}}">${{m.status}}</span></td>
          </tr>`).join('');
      }},

      renderAlerts() {{
        const activeCount = this.alerts.filter(a => a.status === 'active').length;
        const critCount = this.alerts.filter(a => a.status === 'active' && a.priority === 'critical').length;
        document.getElementById('kpi-critical-alerts').innerText = critCount;
        document.getElementById('sidebar-alert-badge').innerText = activeCount;
        const hdrBadge = document.getElementById('header-alert-badge');
        hdrBadge.innerText = activeCount;
        hdrBadge.classList.toggle('d-none', activeCount === 0);

        const quick = document.getElementById('quick-alerts-container');
        const list = document.getElementById('demo-alerts-list');
        if (!this.alerts.length) {{
          quick.innerHTML = '<div class="p-4 text-center text-muted small">All fleet alerts nominal. Use fault simulator buttons on Dashboard to test alerts.</div>';
          if (list) list.innerHTML = '<div class="auto-card text-center text-muted py-5">No active alerts triggered. Click <strong>Simulate Low Tire (22 PSI)</strong> or <strong>Overheat</strong> on the Dashboard.</div>';
          return;
        }}
        quick.innerHTML = this.alerts.slice(0, 5).map(a => `
          <div class="notif-item">
            <span class="notif-badge-dot bg-${{a.priority === 'critical' ? 'danger' : 'warning'}}"></span>
            <div class="flex-grow-1">
              <div class="d-flex justify-content-between"><span class="fw-bold small text-white">${{a.title}}</span><span class="text-muted small">${{a.time}}</span></div>
              <div class="text-secondary small">${{a.vehicleName}}: ${{a.message}}</div>
            </div>
          </div>`).join('');
        if (list) {{
          list.innerHTML = this.alerts.map(a => `
            <div class="auto-card mb-3 d-flex justify-content-between align-items-center">
              <div>
                <span class="badge bg-${{a.priority === 'critical' ? 'danger' : 'warning text-dark'}} me-2">${{a.priority.toUpperCase()}}</span>
                <strong class="text-white">${{a.title}}</strong> &bull; <span class="text-primary small">${{a.vehicleName}}</span>
                <div class="text-secondary small mt-1">${{a.message}} (${{a.time}})</div>
              </div>
              <button class="btn btn-sm btn-auto-outline" onclick="DemoApp.alerts = DemoApp.alerts.filter(x => x.id !== ${{a.id}}); DemoApp.renderAlerts();">Resolve</button>
            </div>`).join('');
        }}
      }}
    }};

    document.addEventListener('DOMContentLoaded', () => DemoApp.init());
  </script>
</body>
</html>
"""


def main() -> None:
    if SITE_DIR.exists():
        shutil.rmtree(SITE_DIR)
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copytree(STATIC_SRC, SITE_DIR / "static")
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")

    tpms_svg = extract_tpms_svg()
    (SITE_DIR / "index.html").write_text(build_index_html(tpms_svg), encoding="utf-8")
    print(f"Built GitHub Pages interactive preview at {SITE_DIR}")


if __name__ == "__main__":
    main()

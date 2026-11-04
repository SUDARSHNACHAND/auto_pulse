/**
 * AutoPulse Live Telemetry Socket Client
 * Handles real-time WebSocket communication, stream room scoping, and DOM metric updates.
 */

const TelemetryClient = {
    socket: null,
    vehicleId: null,
    connected: false,
    updateListeners: [],

    init(vehicleId) {
        this.vehicleId = vehicleId;
        if (!window.io) {
            console.warn('[TelemetryClient] Socket.IO client library not loaded, using REST polling fallback.');
            this.startPollingFallback();
            return;
        }

        this.socket = io({
            reconnection: true,
            reconnectionAttempts: 10,
            reconnectionDelay: 1000
        });

        this.setupHandlers();
    },

    setupHandlers() {
        this.socket.on('connect', () => {
            console.log('[TelemetryClient] Socket connected, joining vehicle room:', this.vehicleId);
            this.connected = true;
            this.updateConnectionBadge('connected');
            if (this.vehicleId) {
                this.socket.emit('join_vehicle', { vehicle_id: this.vehicleId });
            }
        });

        this.socket.on('disconnect', () => {
            console.warn('[TelemetryClient] Socket disconnected');
            this.connected = false;
            this.updateConnectionBadge('disconnected');
        });

        this.socket.on('telemetry_update', (data) => {
            this.handleTelemetryData(data);
        });

        this.socket.on('event_injected', (data) => {
            AutoPulse.showToast(`Simulation event applied: ${data.event}`, 'warning');
        });
    },

    switchVehicle(newVehicleId) {
        if (this.socket && this.connected) {
            if (this.vehicleId) {
                this.socket.emit('leave_vehicle', { vehicle_id: this.vehicleId });
            }
            this.vehicleId = newVehicleId;
            this.socket.emit('join_vehicle', { vehicle_id: newVehicleId });
            console.log(`[TelemetryClient] Switched stream to Vehicle #${newVehicleId}`);
        } else {
            this.vehicleId = newVehicleId;
        }
    },

    handleTelemetryData(data) {
        // Validate vehicle ID matches current stream
        if (data.vehicle_id && parseInt(data.vehicle_id) !== parseInt(this.vehicleId)) {
            return; // Discard data intended for another vehicle room
        }

        // Update DOM numerical values
        this.updateText('telemetry-speed', Math.round(data.speed));
        this.updateText('telemetry-rpm', Math.round(data.rpm));
        this.updateText('telemetry-engine-temp', data.engine_temp?.toFixed(1));
        this.updateText('telemetry-coolant-temp', data.coolant_temp?.toFixed(1));
        this.updateText('telemetry-engine-load', data.engine_load?.toFixed(1));
        this.updateText('telemetry-battery-voltage', data.battery_voltage?.toFixed(2));
        this.updateText('telemetry-fuel-level', data.fuel_level?.toFixed(1));
        this.updateText('telemetry-consumption', data.current_consumption?.toFixed(1));
        this.updateText('telemetry-last-updated', new Date().toLocaleTimeString());

        // Tire Pressures
        this.updateText('telemetry-tire-fl', data.tire_pressure_fl?.toFixed(1));
        this.updateText('telemetry-tire-fr', data.tire_pressure_fr?.toFixed(1));
        this.updateText('telemetry-tire-rl', data.tire_pressure_rl?.toFixed(1));
        this.updateText('telemetry-tire-rr', data.tire_pressure_rr?.toFixed(1));
        this.updateTPMSState(data);

        // Hybrid stats if present
        if (data.hv_soc_pct !== undefined && data.hv_soc_pct !== null) {
            this.updateText('telemetry-hv-soc', data.hv_soc_pct?.toFixed(1) + '%');
            this.updateText('telemetry-hv-voltage', data.hv_voltage?.toFixed(1) + ' V');
            this.updateText('telemetry-hv-status', data.charging_status || 'Standby');
            const hvBar = document.getElementById('telemetry-hv-bar');
            if (hvBar) hvBar.style.width = data.hv_soc_pct + '%';
        }

        // Fuel level progress bar
        const fuelBar = document.getElementById('telemetry-fuel-bar');
        if (fuelBar) fuelBar.style.width = Math.min(100, Math.max(0, data.fuel_level)) + '%';

        // Update Gauges if present
        if (window.Gauges) {
            Gauges.update(data);
        }

        // Update Live Charts if present
        if (window.AutomotiveCharts && typeof AutomotiveCharts.pushLivePoint === 'function') {
            AutomotiveCharts.pushLivePoint(data);
        }

        // Notify custom subscribers
        this.updateListeners.forEach(fn => fn(data));
    },

    updateText(id, text) {
        const el = document.getElementById(id);
        if (el && text !== undefined && text !== null) {
            el.innerText = text;
        }
    },

    updateTPMSState(data) {
        const tires = [
            { id: 'telemetry-tire-rl', halo: 'halo-lr', val: data.tire_pressure_rl, name: 'Left Rear' },
            { id: 'telemetry-tire-fl', halo: 'halo-lf', val: data.tire_pressure_fl, name: 'Left Front' },
            { id: 'telemetry-tire-rr', halo: 'halo-rr', val: data.tire_pressure_rr, name: 'Right Rear' },
            { id: 'telemetry-tire-fr', halo: 'halo-rf', val: data.tire_pressure_fr, name: 'Right Front' }
        ];

        let lowTires = [];
        tires.forEach(t => {
            const valEl = document.getElementById(t.id);
            const haloEl = document.getElementById(t.halo);
            const isLow = t.val !== undefined && t.val < 28.0;

            if (valEl) {
                if (isLow) {
                    valEl.classList.add('text-danger');
                    lowTires.push(t.name);
                } else {
                    valEl.classList.remove('text-danger');
                }
            }
            if (haloEl) {
                if (isLow) {
                    haloEl.classList.add('active');
                } else {
                    haloEl.classList.remove('active');
                }
            }
        });

        const headerAlert = document.getElementById('tpms-header-alert');
        if (headerAlert) {
            if (lowTires.length > 0) {
                headerAlert.className = 'tpms-header-alert text-warning';
                headerAlert.innerHTML = `<i class="bi bi-exclamation-triangle-fill text-warning"></i> Low pressure on ${lowTires.join(', ').toLowerCase()} tire`;
            } else {
                headerAlert.className = 'tpms-header-alert text-success';
                headerAlert.innerHTML = `<i class="bi bi-check-circle-fill"></i> All tires nominal`;
            }
        }
    },

    updateConnectionBadge(status) {
        const badge = document.getElementById('telemetry-connection-status');
        if (!badge) return;

        if (status === 'connected') {
            badge.className = 'status-pill connected';
            badge.innerHTML = '<span class="status-dot"></span> Live Stream Active';
        } else {
            badge.className = 'status-pill disconnected';
            badge.innerHTML = '<span class="status-dot"></span> Offline / Reconnecting';
        }
    },

    startPollingFallback() {
        setInterval(async () => {
            if (!this.vehicleId) return;
            try {
                const res = await fetch(`/api/vehicles/${this.vehicleId}/telemetry`);
                if (res.ok) {
                    const json = await res.json();
                    if (json.telemetry) {
                        this.handleTelemetryData(json.telemetry);
                    }
                }
            } catch (err) {
                console.error('Polling fallback error:', err);
            }
        }, 1500);
    },

    injectSimulationEvent(eventType) {
        if (this.socket && this.connected) {
            this.socket.emit('inject_simulation_event', {
                vehicle_id: this.vehicleId,
                event_type: eventType
            });
        } else {
            fetch(`/api/vehicles/${this.vehicleId}/telemetry/inject`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ event_type: eventType })
            });
        }
    }
};


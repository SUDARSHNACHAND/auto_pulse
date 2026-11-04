/**
 * AutoPulse Core Frontend Application Controller
 * Handles global UI state, active vehicle switching, and user interactions.
 */

const AutoPulse = {
    activeVehicleId: null,

    init() {
        this.bindEvents();
        this.initMobileSidebar();
        console.log('[AutoPulse] UI Application initialized.');
    },

    bindEvents() {
        // Vehicle switchers
        document.querySelectorAll('.vehicle-select-action').forEach(el => {
            el.addEventListener('click', (e) => {
                e.preventDefault();
                const vId = el.getAttribute('data-vehicle-id');
                if (vId) this.selectVehicle(vId);
            });
        });
    },

    initMobileSidebar() {
        const toggleBtn = document.querySelector('.sidebar-toggle-btn');
        const sidebar = document.querySelector('.app-sidebar');
        if (toggleBtn && sidebar) {
            toggleBtn.addEventListener('click', () => {
                sidebar.classList.toggle('show');
            });
        }
    },

    async selectVehicle(vehicleId) {
        try {
            const res = await fetch(`/api/vehicles/select/${vehicleId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await res.json();
            if (res.ok) {
                // Keep query param in URL and reload to refresh vehicle-dependent context
                const url = new URL(window.location.href);
                url.searchParams.set('vehicle_id', vehicleId);
                window.location.href = url.toString();
            } else {
                console.error('Failed to select vehicle:', data);
            }
        } catch (err) {
            console.error('Vehicle select error:', err);
        }
    },

    showToast(message, type = 'info') {
        const toastContainer = document.getElementById('toast-container');
        if (!toastContainer) return;

        const toastId = 'toast-' + Date.now();
        const bgClass = type === 'success' ? 'bg-success' : (type === 'danger' ? 'bg-danger' : 'bg-primary');
        const html = `
            <div id="${toastId}" class="toast align-items-center text-white ${bgClass} border-0 show mb-2" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">${message}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                </div>
            </div>
        `;
        toastContainer.insertAdjacentHTML('beforeend', html);
        setTimeout(() => {
            const el = document.getElementById(toastId);
            if (el) el.remove();
        }, 4000);
    },

    async acknowledgeAlert(alertId, btnEl) {
        try {
            const res = await fetch(`/api/alerts/${alertId}/acknowledge`, { method: 'PATCH' });
            if (res.ok) {
                this.showToast('Alert acknowledged', 'success');
                if (btnEl) {
                    btnEl.closest('tr, .alert-card, .notif-item')?.classList.add('opacity-50');
                    btnEl.disabled = true;
                    btnEl.innerText = 'Acknowledged';
                }
            }
        } catch (e) {
            console.error('Acknowledge alert failed:', e);
        }
    },

    async resolveAlert(alertId, btnEl) {
        try {
            const res = await fetch(`/api/alerts/${alertId}/resolve`, { method: 'PATCH' });
            if (res.ok) {
                this.showToast('Alert resolved', 'success');
                if (btnEl) {
                    const row = btnEl.closest('tr, .alert-card, .notif-item');
                    if (row) row.remove();
                }
            }
        } catch (e) {
            console.error('Resolve alert failed:', e);
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    AutoPulse.init();
});

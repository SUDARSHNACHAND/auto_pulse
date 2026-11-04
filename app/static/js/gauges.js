/**
 * AutoPulse Radial Canvas Gauges
 * Renders high-performance speedometer, tachometer, and thermal dials.
 */

const Gauges = {
    speedGauge: null,
    rpmGauge: null,
    tempGauge: null,

    init() {
        this.speedCanvas = document.getElementById('speed-gauge-canvas');
        this.rpmCanvas = document.getElementById('rpm-gauge-canvas');
        this.tempCanvas = document.getElementById('temp-gauge-canvas');

        this.currentSpeed = 0;
        this.currentRPM = 0;
        this.currentTemp = 90;

        this.renderAll();
    },

    update(data) {
        if (data.speed !== undefined) this.currentSpeed = data.speed;
        if (data.rpm !== undefined) this.currentRPM = data.rpm;
        if (data.engine_temp !== undefined) this.currentTemp = data.engine_temp;
        this.renderAll();
    },

    renderAll() {
        if (this.speedCanvas) this.drawGauge(this.speedCanvas, this.currentSpeed, 0, 260, 'km/h', '#1687FF', 200);
        if (this.rpmCanvas) this.drawGauge(this.rpmCanvas, this.currentRPM, 0, 8000, 'RPM', '#00D2FF', 6500);
        if (this.tempCanvas) this.drawGauge(this.tempCanvas, this.currentTemp, 40, 130, '°C', '#20C997', 105);
    },

    drawGauge(canvas, value, min, max, unit, primaryColor, warningThreshold) {
        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;
        ctx.clearRect(0, 0, width, height);

        const cx = width / 2;
        const cy = height - 20;
        const radius = Math.min(cx - 20, cy - 20);

        const startAngle = Math.PI * 0.85;
        const endAngle = Math.PI * 2.15;
        const totalAngle = endAngle - startAngle;

        // Background Track Arc
        ctx.beginPath();
        ctx.arc(cx, cy, radius, startAngle, endAngle);
        ctx.lineWidth = 14;
        ctx.strokeStyle = '#1A212E';
        ctx.lineCap = 'round';
        ctx.stroke();

        // Warning/Redline Zone Arc
        if (warningThreshold) {
            const warningFraction = Math.max(0, Math.min(1, (warningThreshold - min) / (max - min)));
            const warningStartAngle = startAngle + warningFraction * totalAngle;
            ctx.beginPath();
            ctx.arc(cx, cy, radius, warningStartAngle, endAngle);
            ctx.lineWidth = 14;
            ctx.strokeStyle = 'rgba(240, 82, 82, 0.4)';
            ctx.lineCap = 'round';
            ctx.stroke();
        }

        // Active Value Arc
        const clampedVal = Math.max(min, Math.min(max, value));
        const valFraction = (clampedVal - min) / (max - min);
        const currentAngle = startAngle + (valFraction * totalAngle);

        const activeGradient = ctx.createLinearGradient(0, cy, width, cy);
        activeGradient.addColorStop(0, primaryColor);
        activeGradient.addColorStop(1, value >= warningThreshold ? '#F05252' : '#00D2FF');

        ctx.beginPath();
        ctx.arc(cx, cy, radius, startAngle, currentAngle);
        ctx.lineWidth = 14;
        ctx.strokeStyle = activeGradient;
        ctx.lineCap = 'round';
        ctx.stroke();

        // Inner Glow Indicator
        const needleX = cx + (radius - 10) * Math.cos(currentAngle);
        const needleY = cy + (radius - 10) * Math.sin(currentAngle);

        ctx.beginPath();
        ctx.arc(needleX, needleY, 5, 0, Math.PI * 2);
        ctx.fillStyle = '#FFFFFF';
        ctx.shadowColor = primaryColor;
        ctx.shadowBlur = 10;
        ctx.fill();
        ctx.shadowBlur = 0; // reset
    }
};

document.addEventListener('DOMContentLoaded', () => {
    Gauges.init();
});

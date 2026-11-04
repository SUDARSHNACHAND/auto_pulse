/**
 * AutoPulse Chart.js Automotive Visualization Configurations
 */

const AutomotiveCharts = {
    liveChart: null,
    fuelChart: null,
    garageChart: null,

    defaultFont: {
        family: "'Inter', sans-serif",
        size: 11
    },

    commonGridOptions: {
        color: 'rgba(255, 255, 255, 0.05)',
        borderColor: 'rgba(255, 255, 255, 0.1)',
        tickColor: 'transparent'
    },

    initLiveChart(canvasId, initialLabels = [], initialTemps = [], initialRpms = []) {
        const el = document.getElementById(canvasId);
        if (!el || !window.Chart) return;

        const ctx = el.getContext('2d');
        this.liveChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: initialLabels.length ? initialLabels : ['-20s', '-15s', '-10s', '-5s', 'Now'],
                datasets: [
                    {
                        label: 'Engine Temp (°C)',
                        data: initialTemps.length ? initialTemps : [88, 90, 92, 91, 93],
                        borderColor: '#1687FF',
                        backgroundColor: 'rgba(22, 135, 255, 0.1)',
                        borderWidth: 2,
                        tension: 0.35,
                        fill: true,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Engine RPM (x100)',
                        data: initialRpms.length ? initialRpms.map(r => r / 100) : [8, 18, 26, 22, 15],
                        borderColor: '#20C997',
                        borderWidth: 2,
                        tension: 0.35,
                        fill: false,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: {
                        labels: { color: '#929BAA', font: this.defaultFont }
                    },
                    tooltip: {
                        backgroundColor: '#171C25',
                        borderColor: 'rgba(255,255,255,0.1)',
                        borderWidth: 1,
                        titleColor: '#F5F7FA',
                        bodyColor: '#929BAA'
                    }
                },
                scales: {
                    x: { grid: this.commonGridOptions, ticks: { color: '#929BAA', font: this.defaultFont } },
                    y: {
                        position: 'left',
                        min: 60,
                        max: 130,
                        grid: this.commonGridOptions,
                        ticks: { color: '#1687FF', font: this.defaultFont }
                    },
                    y1: {
                        position: 'right',
                        min: 0,
                        max: 80,
                        grid: { drawOnChartArea: false },
                        ticks: { color: '#20C997', font: this.defaultFont }
                    }
                }
            }
        });
    },

    pushLivePoint(data) {
        if (!this.liveChart) return;
        const nowStr = new Date().toLocaleTimeString().split(' ')[0];
        
        // Keep max 20 points
        if (this.liveChart.data.labels.length > 20) {
            this.liveChart.data.labels.shift();
            this.liveChart.data.datasets[0].data.shift();
            this.liveChart.data.datasets[1].data.shift();
        }

        this.liveChart.data.labels.push(nowStr);
        this.liveChart.data.datasets[0].data.push(data.engine_temp);
        this.liveChart.data.datasets[1].data.push(data.rpm / 100);
        this.liveChart.update('none'); // silent update without disruptive redraw
    },

    initFuelChart(canvasId, labels, dataPoints) {
        const el = document.getElementById(canvasId);
        if (!el || !window.Chart) return;

        const ctx = el.getContext('2d');
        this.fuelChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Consumption (L/100 km)',
                    data: dataPoints,
                    backgroundColor: 'rgba(22, 135, 255, 0.65)',
                    borderColor: '#1687FF',
                    borderWidth: 1,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: '#929BAA', font: this.defaultFont } }
                },
                scales: {
                    x: { grid: this.commonGridOptions, ticks: { color: '#929BAA', font: this.defaultFont } },
                    y: { grid: this.commonGridOptions, ticks: { color: '#929BAA', font: this.defaultFont } }
                }
            }
        });
    },

    initGarageComparisonChart(canvasId, labels, healthScores, costs) {
        const el = document.getElementById(canvasId);
        if (!el || !window.Chart) return;

        const ctx = el.getContext('2d');
        this.garageChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Vehicle Health %',
                        data: healthScores,
                        backgroundColor: 'rgba(32, 201, 151, 0.7)',
                        borderRadius: 6,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Maint Expenses ($)',
                        data: costs,
                        backgroundColor: 'rgba(245, 185, 66, 0.7)',
                        borderRadius: 6,
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { grid: this.commonGridOptions, ticks: { color: '#929BAA', font: this.defaultFont } },
                    y: {
                        position: 'left',
                        min: 50,
                        max: 100,
                        grid: this.commonGridOptions,
                        ticks: { color: '#20C997', font: this.defaultFont }
                    },
                    y1: {
                        position: 'right',
                        grid: { drawOnChartArea: false },
                        ticks: { color: '#F5B942', font: this.defaultFont }
                    }
                }
            }
        });
    }
};

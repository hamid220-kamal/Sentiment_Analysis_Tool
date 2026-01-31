// Charts Module

let trendChart = null;
let confidenceChart = null;
let batchChart = null;

/**
 * Initialize Sentiment Trend Chart
 */
function initTrendChart(data) {
    const ctx = document.getElementById('trendChart');
    if (!ctx) return;

    if (trendChart) {
        trendChart.destroy();
    }

    const labels = data.map(d => new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));

    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [
                {
                    label: 'Positive',
                    data: data.map(d => d.positive),
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Negative',
                    data: data.map(d => d.negative),
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: '#f1f5f9',
                        font: { family: 'Inter' }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#94a3b8' },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' }
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' }
                }
            }
        }
    });
}

/**
 * Initialize Confidence Distribution Chart
 */
function initConfidenceChart(data) {
    const ctx = document.getElementById('confidenceChart');
    if (!ctx) return;

    if (confidenceChart) {
        confidenceChart.destroy();
    }

    confidenceChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Low (50-60%)', 'Medium (60-75%)', 'High (75-90%)', 'Very High (90-100%)'],
            datasets: [{
                data: [data.low, data.medium, data.high, data.very_high],
                backgroundColor: [
                    '#ef4444',
                    '#f59e0b',
                    '#6366f1',
                    '#10b981'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#f1f5f9',
                        font: { family: 'Inter' },
                        padding: 15
                    }
                }
            }
        }
    });
}

/**
 * Initialize Batch Results Chart
 */
function initBatchChart(positive, negative) {
    const ctx = document.getElementById('batchChart');
    if (!ctx) return;

    if (batchChart) {
        batchChart.destroy();
    }

    batchChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Positive', 'Negative'],
            datasets: [{
                data: [positive, negative],
                backgroundColor: ['#10b981', '#ef4444'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#f1f5f9',
                        font: { family: 'Inter', size: 14 },
                        padding: 20
                    }
                }
            }
        }
    });
}

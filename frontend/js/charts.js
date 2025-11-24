let trendChart = null;
let productsChart = null;
let seasonalityChart = null;
let geoChart = null;

const chartColors = {
    primary: '#3498db',
    secondary: '#2c3e50',
    success: '#27ae60',
    warning: '#f39c12',
    danger: '#e74c3c',
    light: '#ecf0f1',
    dark: '#34495e'
};

function createTrendChart(trendsData) {
    const ctx = document.getElementById('trendChart').getContext('2d');
    
    if (trendChart) {
        trendChart.destroy();
    }
    
    const sampleData = {
        labels: ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun'],
        datasets: [{
            label: 'Ventas',
            data: [65000, 59000, 80000, 81000, 56000, 75000],
            borderColor: chartColors.primary,
            backgroundColor: 'rgba(52, 152, 219, 0.1)',
            tension: 0.4,
            fill: true
        }]
    };
    
    trendChart = new Chart(ctx, {
        type: 'line',
        data: sampleData,
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Tendencia de Ventas Mensuales'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

function createProductsChart(productsData) {
    const ctx = document.getElementById('productsChart').getContext('2d');
    
    if (productsChart) {
        productsChart.destroy();
    }
    
    const topProducts = productsData.top_products || [];
    const labels = topProducts.map(p => p.producto);
    const data = topProducts.map(p => p.venta_total);
    
    productsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Ventas Totales',
                data: data,
                backgroundColor: chartColors.primary,
                borderColor: chartColors.secondary,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            plugins: {
                title: {
                    display: true,
                    text: 'Top Productos por Ventas'
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

function createSeasonalityChart(seasonalityData) {
    const ctx = document.getElementById('seasonalityChart').getContext('2d');
    
    if (seasonalityChart) {
        seasonalityChart.destroy();
    }
    
    const monthlyData = seasonalityData.estacionalidad_mensual || {};
    const labels = Object.keys(monthlyData).map(month => {
        const months = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'];
        return months[parseInt(month) - 1] || month;
    });
    const data = Object.values(monthlyData);
    
    seasonalityChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Ventas por Mes',
                data: data,
                backgroundColor: chartColors.warning,
                borderColor: chartColors.dark,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Distribución de Ventas por Mes'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

function createGeoChart(geoData) {
    const ctx = document.getElementById('geoChart').getContext('2d');
    
    if (geoChart) {
        geoChart.destroy();
    }
    
    if (!geoData.has_geographic_data) {
        ctx.font = '16px Arial';
        ctx.fillStyle = '#666';
        ctx.fillText('No hay datos geográficos disponibles', 50, 50);
        return;
    }
    
    const distribution = geoData.distribucion_ciudades || [];
    const labels = distribution.map(item => item.ciudad);
    const data = distribution.map(item => item.venta_total);
    
    geoChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    chartColors.primary,
                    chartColors.success,
                    chartColors.warning,
                    chartColors.danger,
                    chartColors.secondary,
                    '#9b59b6',
                    '#1abc9c'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Ventas por Ciudad'
                },
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function destroyCharts() {
    if (trendChart) trendChart.destroy();
    if (productsChart) productsChart.destroy();
    if (seasonalityChart) seasonalityChart.destroy();
    if (geoChart) geoChart.destroy();
    
    trendChart = null;
    productsChart = null;
    seasonalityChart = null;
    geoChart = null;
}
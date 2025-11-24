function showDashboard(summary, trends, products, geographic, seasonality, diagnostic) {
    document.getElementById('loading-section').style.display = 'none';
    document.getElementById('dashboard-section').style.display = 'block';
    
    updateSummaryCards(summary);
    createTrendChart(trends);
    createProductsChart(products);
    createSeasonalityChart(seasonality);
    createGeoChart(geographic);
    updateDetailedAnalysis(products, trends, geographic, seasonality, diagnostic);
}

function updateSummaryCards(summary) {
    document.getElementById('totalSales').textContent = `$${summary.total_ventas?.toLocaleString() || '0'}`;
    document.getElementById('totalTransactions').textContent = summary.total_transacciones?.toLocaleString() || '0';
    document.getElementById('uniqueProducts').textContent = summary.productos_unicos?.toLocaleString() || '0';
    document.getElementById('uniqueCustomers').textContent = summary.clientes_unicos?.toLocaleString() || '0';
}

function updateDetailedAnalysis(products, trends, geographic, seasonality, diagnostic) {
    updateProductsAnalysis(products);
    updateTrendsAnalysis(trends);
    updateGeoAnalysis(geographic);
    updateSeasonalityAnalysis(seasonality);
    updateDiagnosticAnalysis(diagnostic);
}

function updateProductsAnalysis(products) {
    const container = document.getElementById('productsAnalysis');
    
    if (products.error) {
        container.innerHTML = `<p class="error">${products.error}</p>`;
        return;
    }
    
    let html = `
        <h4>Top 10 Productos</h4>
        <table class="analysis-table">
            <thead>
                <tr>
                    <th>Producto</th>
                    <th>Ventas Totales</th>
                    <th>Transacciones</th>
                    <th>Cantidad Vendida</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    products.top_products?.forEach(product => {
        html += `
            <tr>
                <td>${product.producto}</td>
                <td>$${product.venta_total?.toLocaleString()}</td>
                <td>${product.transacciones}</td>
                <td>${product.cantidad_total || 'N/A'}</td>
            </tr>
        `;
    });
    
    html += `
            </tbody>
        </table>
    `;
    
    if (products.bottom_products?.length > 0) {
        html += `
            <h4 style="margin-top: 2rem;">Productos con Menor Desempeño</h4>
            <div class="product-tags">
        `;
        
        products.bottom_products.forEach(product => {
            html += `<span class="metric-badge neutral">${product.producto}</span>`;
        });
        
        html += `</div>`;
    }
    
    container.innerHTML = html;
}

function updateTrendsAnalysis(trends) {
    const container = document.getElementById('trendsAnalysis');
    
    if (trends.error) {
        container.innerHTML = `<p class="error">${trends.error}</p>`;
        return;
    }
    
    const growthClass = trends.crecimiento_total >= 0 ? 'positive' : 'negative';
    const growthIcon = trends.crecimiento_total >= 0 ? '📈' : '📉';
    
    container.innerHTML = `
        <div class="trends-metrics">
            <div class="metric-badge ${growthClass}">
                ${growthIcon} Crecimiento: ${trends.crecimiento_total}%
            </div>
            <div class="metric-badge neutral">
                📊 Tasa Diaria: ${trends.tasa_crecimiento_diaria}%
            </div>
            <div class="metric-badge positive">
                💰 Venta Máxima: $${trends.venta_maxima_diaria?.toLocaleString()}
            </div>
            <div class="metric-badge neutral">
                📅 Días Analizados: ${trends.dias_analizados}
            </div>
        </div>
        
        ${trends.dias_pico_ventas?.length > 0 ? `
            <h4 style="margin-top: 1rem;">Días Pico de Ventas</h4>
            <ul>
                ${trends.dias_pico_ventas.map(day => `
                    <li>${new Date(day.fecha).toLocaleDateString()}: $${day.total_venta?.toLocaleString()}</li>
                `).join('')}
            </ul>
        ` : ''}
    `;
}

function updateGeoAnalysis(geographic) {
    const container = document.getElementById('geoAnalysis');
    
    if (!geographic.has_geographic_data) {
        container.innerHTML = `
            <p>No se encontraron datos geográficos en el archivo.</p>
            <p><em>Asegúrate de incluir una columna "ciudad" en tus datos.</em></p>
        `;
        return;
    }
    
    let html = `
        <h4>Distribución por Ciudad</h4>
        <table class="analysis-table">
            <thead>
                <tr>
                    <th>Ciudad</th>
                    <th>Ventas Totales</th>
                    <th>Transacciones</th>
                    <th>Clientes Únicos</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    geographic.distribucion_ciudades?.forEach(city => {
        html += `
            <tr>
                <td>${city.ciudad}</td>
                <td>$${city.venta_total?.toLocaleString()}</td>
                <td>${city.transacciones}</td>
                <td>${city.clientes_unicos || 'N/A'}</td>
            </tr>
        `;
    });
    
    html += `
            </tbody>
        </table>
        
        <div class="metric-badge positive" style="margin-top: 1rem;">
            🏆 Ciudad Top: ${geographic.ciudad_top_ventas}
        </div>
    `;
    
    container.innerHTML = html;
}

function updateSeasonalityAnalysis(seasonality) {
    const container = document.getElementById('seasonalityAnalysis');
    
    if (seasonality.error) {
        container.innerHTML = `<p class="error">${seasonality.error}</p>`;
        return;
    }
    
    const months = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 
                   'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
    
    container.innerHTML = `
        <div class="seasonality-metrics">
            <div class="metric-badge positive">
                📅 Mes Pico: ${months[seasonality.mes_pico - 1] || seasonality.mes_pico}
            </div>
            <div class="metric-badge neutral">
                💰 Ventas Mes Pico: $${seasonality.ventas_mes_pico?.toLocaleString()}
            </div>
            <div class="metric-badge warning">
                📊 Día Semana Pico: ${seasonality.dia_semana_pico}
            </div>
        </div>
        
        <h4 style="margin-top: 1rem;">Distribución Mensual</h4>
        <div class="monthly-distribution">
            ${Object.entries(seasonality.estacionalidad_mensual || {}).map(([month, sales]) => `
                <div class="metric-badge neutral">
                    ${months[parseInt(month) - 1]}: $${sales?.toLocaleString()}
                </div>
            `).join('')}
        </div>
    `;
}

function updateDiagnosticAnalysis(diagnostic) {
    const container = document.getElementById('diagnosticAnalysis');
    
    if (!diagnostic) {
        container.innerHTML = '<p>No hay información de diagnóstico disponible.</p>';
        return;
    }
    
    let html = '<div class="data-diagnostic">';
    
    if (diagnostic.data_quality) {
        html += `
            <h4>📈 Resumen de Calidad</h4>
            <div class="metric-badge neutral">
                📊 Filas: ${diagnostic.data_quality.total_rows}
            </div>
            <div class="metric-badge neutral">
                📋 Columnas: ${diagnostic.data_quality.total_columns}
            </div>
            <div class="metric-badge positive">
                💰 Ventas Totales: $${diagnostic.data_quality.total_sales?.toLocaleString()}
            </div>
        `;
    }
    
    if (diagnostic.missing_values && Object.keys(diagnostic.missing_values).length > 0) {
        html += '<h4>⚠️ Valores Faltantes</h4><div class="issue-list">';
        for (const [col, info] of Object.entries(diagnostic.missing_values)) {
            const severity = info.percentage > 20 ? 'high' : info.percentage > 5 ? 'medium' : 'low';
            html += `
                <div class="issue-item">
                    <span class="issue-severity ${severity}"></span>
                    <strong>${col}:</strong> ${info.count} valores (${info.percentage.toFixed(1)}%)
                </div>
            `;
        }
        html += '</div>';
    }
    
    if (diagnostic.invalid_values && Object.keys(diagnostic.invalid_values).length > 0) {
        html += '<h4>❌ Valores Inválidos</h4><div class="issue-list">';
        for (const [issue, count] of Object.entries(diagnostic.invalid_values)) {
            html += `
                <div class="issue-item">
                    <span class="issue-severity medium"></span>
                    <strong>${issue}:</strong> ${count} ocurrencias
                </div>
            `;
        }
        html += '</div>';
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function openTab(tabName) {
    const tabContents = document.getElementsByClassName('tab-content');
    for (let i = 0; i < tabContents.length; i++) {
        tabContents[i].classList.remove('active');
    }
    
    const tabHeaders = document.getElementsByClassName('tab-header');
    for (let i = 0; i < tabHeaders.length; i++) {
        tabHeaders[i].classList.remove('active');
    }
    
    document.getElementById(tabName).classList.add('active');
    event.currentTarget.classList.add('active');
}

async function exportToExcel() {
    if (!currentFileId) {
        alert('No hay archivo para exportar');
        return;
    }
    
    try {
        await salesAPI.exportToExcel(currentFileId);
        alert('Reporte exportado exitosamente');
    } catch (error) {
        alert('Error exportando: ' + error.message);
    }
}

function resetAnalysis() {
    destroyCharts();
    currentFileId = null;
    
    document.getElementById('dashboard-section').style.display = 'none';
    document.getElementById('loading-section').style.display = 'none';
    document.getElementById('upload-section').style.display = 'block';
    
    resetUpload();
}
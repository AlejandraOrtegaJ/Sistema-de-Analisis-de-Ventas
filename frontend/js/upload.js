let currentFileId = null;
let uploadArea = null;
let fileInput = null;

function initUpload() {
    uploadArea = document.getElementById('uploadArea');
    fileInput = document.getElementById('fileInput');
    
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    fileInput.addEventListener('change', handleFileSelect);
}

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        processFile(files[0]);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        processFile(files[0]);
    }
}

async function processFile(file) {
    try {
        const validTypes = ['.csv', '.xlsx', '.xls'];
        const fileExt = '.' + file.name.split('.').pop().toLowerCase();
        
        if (!validTypes.includes(fileExt)) {
            throw new Error('Tipo de archivo no válido. Use CSV o Excel.');
        }
        
        showFileInfo(file);
        
        const result = await salesAPI.uploadFile(file);
        
        if (result.file_id) {
            currentFileId = result.file_id;
            showPreview(result.preview, result.columns, result.data_issues);
        } else {
            throw new Error(result.error || 'Error procesando archivo');
        }
        
    } catch (error) {
        alert('Error: ' + error.message);
        resetUpload();
    }
}

function showFileInfo(file) {
    const fileInfo = document.getElementById('fileInfo');
    fileInfo.innerHTML = `
        <strong>Archivo:</strong> ${file.name}<br>
        <strong>Tamaño:</strong> ${(file.size / 1024 / 1024).toFixed(2)} MB<br>
        <strong>Tipo:</strong> ${file.type || 'Desconocido'}
    `;
    fileInfo.style.display = 'block';
}

function showPreview(previewData, columns, dataIssues) {
    const previewSection = document.getElementById('preview-section');
    const previewHeaders = document.getElementById('previewHeaders');
    const previewBody = document.getElementById('previewBody');
    const dataQuality = document.getElementById('dataQuality');
    
    previewHeaders.innerHTML = '';
    previewBody.innerHTML = '';
    
    columns.forEach(column => {
        const th = document.createElement('th');
        th.textContent = column;
        previewHeaders.appendChild(th);
    });
    
    previewData.forEach(row => {
        const tr = document.createElement('tr');
        columns.forEach(column => {
            const td = document.createElement('td');
            td.textContent = row[column] || '';
            tr.appendChild(td);
        });
        previewBody.appendChild(tr);
    });
    
    if (dataIssues) {
        showDataQualityInfo(dataIssues);
        dataQuality.style.display = 'block';
    }
    
    previewSection.style.display = 'block';
}

function showDataQualityInfo(dataIssues) {
    const dataQuality = document.getElementById('dataQuality');
    let html = '<h4>📊 Calidad de Datos</h4>';
    
    if (dataIssues.missing_values && Object.keys(dataIssues.missing_values).length > 0) {
        html += '<p><strong>Valores faltantes:</strong></p><ul>';
        for (const [col, info] of Object.entries(dataIssues.missing_values)) {
            const severity = info.percentage > 20 ? 'high' : info.percentage > 5 ? 'medium' : 'low';
            html += `<li><span class="issue-severity ${severity}"></span>${col}: ${info.count} (${info.percentage.toFixed(1)}%)</li>`;
        }
        html += '</ul>';
    }
    
    if (dataIssues.data_quality) {
        html += `<p><strong>Resumen:</strong> ${dataIssues.data_quality.total_rows} filas, ${dataIssues.data_quality.total_columns} columnas</p>`;
    }
    
    dataQuality.innerHTML = html;
}

function resetUpload() {
    currentFileId = null;
    fileInput.value = '';
    
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('preview-section').style.display = 'none';
    document.getElementById('dataQuality').style.display = 'none';
    document.getElementById('previewHeaders').innerHTML = '';
    document.getElementById('previewBody').innerHTML = '';
}

async function startAnalysis() {
    if (!currentFileId) {
        alert('Primero sube un archivo válido');
        return;
    }
    
    try {
        document.getElementById('upload-section').style.display = 'none';
        document.getElementById('loading-section').style.display = 'block';
        
        await performCompleteAnalysis();
        
    } catch (error) {
        alert('Error en el análisis: ' + error.message);
        resetAnalysis();
    }
}

async function performCompleteAnalysis() {
    try {
        const [
            summary,
            trends,
            products,
            geographic,
            seasonality,
            diagnostic
        ] = await Promise.all([
            salesAPI.getAnalysisSummary(currentFileId),
            salesAPI.getSalesTrends(currentFileId),
            salesAPI.getProductAnalysis(currentFileId),
            salesAPI.getGeographicAnalysis(currentFileId),
            salesAPI.getSeasonalityAnalysis(currentFileId),
            salesAPI.getDataDiagnostic(currentFileId)
        ]);
        
        showDashboard(summary, trends, products, geographic, seasonality, diagnostic);
        
    } catch (error) {
        throw error;
    }
}

document.addEventListener('DOMContentLoaded', initUpload);
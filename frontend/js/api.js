const API_BASE_URL = 'http://localhost:5000';

class SalesAPI {
    constructor() {
        this.baseURL = API_BASE_URL;
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(`${this.baseURL}/api/upload`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error subiendo archivo');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en uploadFile:', error);
            throw error;
        }
    }

    async getAnalysisSummary(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/summary/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error obteniendo resumen');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getAnalysisSummary:', error);
            throw error;
        }
    }

    async getSalesTrends(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/trends/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error obteniendo tendencias');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getSalesTrends:', error);
            throw error;
        }
    }

    async getProductAnalysis(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/products/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error analizando productos');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getProductAnalysis:', error);
            throw error;
        }
    }

    async getGeographicAnalysis(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/geographic/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error en análisis geográfico');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getGeographicAnalysis:', error);
            throw error;
        }
    }

    async getSeasonalityAnalysis(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/seasonality/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error en análisis de estacionalidad');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getSeasonalityAnalysis:', error);
            throw error;
        }
    }

    async getEnhancedAnalysis(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/enhanced/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error en análisis enriquecido');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getEnhancedAnalysis:', error);
            throw error;
        }
    }

    async getDataDiagnostic(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/analysis/diagnostic/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error en diagnóstico de datos');
            }

            return await response.json();
        } catch (error) {
            console.error('Error en getDataDiagnostic:', error);
            throw error;
        }
    }

    async exportToExcel(fileId) {
        try {
            const response = await fetch(`${this.baseURL}/api/export/excel/${fileId}`);
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Error exportando a Excel');
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `reporte_ventas_${fileId}.xlsx`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            return true;
        } catch (error) {
            console.error('Error en exportToExcel:', error);
            throw error;
        }
    }
}

const salesAPI = new SalesAPI();
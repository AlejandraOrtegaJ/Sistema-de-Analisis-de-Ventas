from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os
from datetime import datetime
from analysis.sales_analyzer import SalesAnalyzer
from analysis.data_processor import DataProcessor
from utils.file_handler import FileHandler

app = Flask(__name__)
CORS(app)

# Configuración EXTENDIDA de CORS
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Configuración de carpetas
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
STATIC_FOLDER = 'static'

# Crear carpetas si no existen
for folder in [UPLOAD_FOLDER, PROCESSED_FOLDER, STATIC_FOLDER]:
    os.makedirs(folder, exist_ok=True)
os.makedirs(os.path.join(STATIC_FOLDER, 'charts'), exist_ok=True)
os.makedirs(os.path.join(STATIC_FOLDER, 'exports'), exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Instancias de servicios
file_handler = FileHandler()
analyzer = SalesAnalyzer()
data_processor = DataProcessor()

@app.route('/')
def home():
    """Endpoint principal"""
    return jsonify({
        "message": "API de Análisis de Ventas funcionando", 
        "version": "2.0.0",
        "status": "active",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/health')
def health_check():
    """Health check para verificar estado del servidor"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "endpoints_available": [
            "/api/upload",
            "/api/analysis/summary/<file_id>",
            "/api/analysis/trends/<file_id>",
            "/api/analysis/products/<file_id>",
            "/api/analysis/geographic/<file_id>",
            "/api/analysis/seasonality/<file_id>",
            "/api/analysis/diagnostic/<file_id>",
            "/api/analysis/complete/<file_id>",
            "/api/export/excel/<file_id>"
        ]
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Endpoint para subir y procesar archivos de ventas"""
    try:
        # Verificar que se envió un archivo
        if 'file' not in request.files:
            return jsonify({'error': 'No se encontró el archivo en la solicitud'}), 400
        
        file = request.files['file']
        
        # Verificar que se seleccionó un archivo
        if file.filename == '':
            return jsonify({'error': 'No se seleccionó ningún archivo'}), 400
        
        print(f"📁 Iniciando procesamiento de archivo: {file.filename}")
        
        # Procesar archivo con FileHandler
        result = file_handler.process_uploaded_file(file, app.config['UPLOAD_FOLDER'])
        
        if result['success']:
            # Leer archivo guardado
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{result['file_id']}.csv")
            df = pd.read_csv(file_path)
            
            print(f"📊 Datos originales: {len(df)} filas, {len(df.columns)} columnas")
            
            # Procesar y limpiar datos con DataProcessor
            df_clean = data_processor.clean_sales_data(df)
            
            print(f"🧹 Datos después de limpieza: {len(df_clean)} filas")
            
            # Guardar versión limpia
            df_clean.to_csv(file_path, index=False)
            
            # Generar diagnóstico de calidad de datos
            data_issues = data_processor.detect_data_issues(df_clean)
            
            # Preparar vista previa
            preview = df_clean.head(10).to_dict('records')
            columns = df_clean.columns.tolist()
            
            # Construir respuesta
            response_data = {
                'message': 'Archivo procesado y validado correctamente',
                'file_id': result['file_id'],
                'columns': columns,
                'preview': preview,
                'row_count': len(df_clean),
                'data_issues': data_issues,
                'cleaning_applied': True,
                'original_rows': len(df),
                'cleaned_rows': len(df_clean),
                'removed_rows': len(df) - len(df_clean)
            }
            
            print(f"✅ Archivo procesado exitosamente: {result['file_id']}")
            return jsonify(response_data)
        else:
            print(f"❌ Error en procesamiento: {result['error']}")
            return jsonify({'error': result['error']}), 400
            
    except Exception as e:
        print(f"💥 Error crítico en upload_file: {str(e)}")
        return jsonify({'error': f'Error procesando archivo: {str(e)}'}), 500

@app.route('/api/analysis/summary/<file_id>')
def get_analysis_summary(file_id):
    """Obtener resumen general de ventas"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        
        # Verificar que el archivo existe
        if not os.path.exists(file_path):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        print(f"📈 Generando resumen para archivo: {file_id}")
        
        # Leer datos
        df = pd.read_csv(file_path)
        
        # Generar resumen
        summary = analyzer.generate_summary(df)
        
        print(f"✅ Resumen generado: {summary.get('total_ventas', 0)} en ventas totales")
        return jsonify(summary)
        
    except Exception as e:
        print(f"💥 Error en get_analysis_summary: {str(e)}")
        return jsonify({'error': f'Error generando resumen: {str(e)}'}), 500

@app.route('/api/analysis/trends/<file_id>')
def get_sales_trends(file_id):
    """Analizar tendencias de ventas en el tiempo"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        df = pd.read_csv(file_path)
        
        print(f"📊 Analizando tendencias para: {file_id}")
        
        # Convertir fechas de forma segura
        if 'fecha' in df.columns:
            df['fecha'] = pd.to_datetime(df['fecha'], errors='coerce')
        
        # Analizar tendencias
        trends = analyzer.analyze_trends(df)
        
        # Generar gráfico si hay fechas válidas
        if 'fecha' in df.columns and df['fecha'].notna().any():
            chart_path = os.path.join(STATIC_FOLDER, 'charts', f'trends_{file_id}.png')
            analyzer.create_trend_chart(df, chart_path)
            trends['chart_url'] = f"/static/charts/trends_{file_id}.png"
            print(f"📈 Gráfico de tendencias generado")
        
        print(f"✅ Tendencias analizadas: {trends.get('dias_analizados', 0)} días")
        return jsonify(trends)
        
    except Exception as e:
        print(f"💥 Error en get_sales_trends: {str(e)}")
        return jsonify({'error': f'Error analizando tendencias: {str(e)}'}), 500

@app.route('/api/analysis/products/<file_id>')
def get_product_analysis(file_id):
    """Análisis de desempeño de productos"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        df = pd.read_csv(file_path)
        
        print(f"🛍️ Analizando productos para: {file_id}")
        
        # Analizar productos
        product_analysis = analyzer.analyze_products(df)
        
        # Generar gráfico de productos
        if 'producto' in df.columns:
            chart_path = os.path.join(STATIC_FOLDER, 'charts', f'products_{file_id}.png')
            analyzer.create_product_chart(df, chart_path)
            product_analysis['chart_url'] = f"/static/charts/products_{file_id}.png"
            print(f"📊 Gráfico de productos generado")
        
        print(f"✅ Productos analizados: {product_analysis.get('total_productos', 0)} productos únicos")
        return jsonify(product_analysis)
        
    except Exception as e:
        print(f"💥 Error en get_product_analysis: {str(e)}")
        return jsonify({'error': f'Error analizando productos: {str(e)}'}), 500

@app.route('/api/analysis/geographic/<file_id>')
def get_geographic_analysis(file_id):
    """Análisis de distribución geográfica"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        df = pd.read_csv(file_path)
        
        print(f"🌍 Analizando distribución geográfica para: {file_id}")
        
        # Analizar datos geográficos
        geo_analysis = analyzer.analyze_geographic(df)
        
        # Generar gráfico si hay datos geográficos
        if geo_analysis['has_geographic_data']:
            chart_path = os.path.join(STATIC_FOLDER, 'charts', f'geo_{file_id}.png')
            analyzer.create_geographic_chart(df, chart_path)
            geo_analysis['chart_url'] = f"/static/charts/geo_{file_id}.png"
            print(f"🗺️ Gráfico geográfico generado: {geo_analysis.get('ciudades_analizadas', 0)} ciudades")
        else:
            print("ℹ️ No se encontraron datos geográficos para análisis")
        
        return jsonify(geo_analysis)
        
    except Exception as e:
        print(f"💥 Error en get_geographic_analysis: {str(e)}")
        return jsonify({'error': f'Error en análisis geográfico: {str(e)}'}), 500

@app.route('/api/analysis/seasonality/<file_id>')
def get_seasonality_analysis(file_id):
    """Análisis de patrones de estacionalidad"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        df = pd.read_csv(file_path)
        
        print(f"📅 Analizando estacionalidad para: {file_id}")
        
        # Convertir fechas de forma segura
        if 'fecha' in df.columns:
            df['fecha'] = pd.to_datetime(df['fecha'], errors='coerce')
        
        # Analizar estacionalidad
        seasonality = analyzer.analyze_seasonality(df)
        
        # Generar gráfico si hay fechas válidas
        if 'fecha' in df.columns and df['fecha'].notna().any():
            chart_path = os.path.join(STATIC_FOLDER, 'charts', f'seasonality_{file_id}.png')
            analyzer.create_seasonality_chart(df, chart_path)
            seasonality['chart_url'] = f"/static/charts/seasonality_{file_id}.png"
            print(f"📈 Gráfico de estacionalidad generado")
        
        print(f"✅ Análisis de estacionalidad completado")
        return jsonify(seasonality)
        
    except Exception as e:
        print(f"💥 Error en get_seasonality_analysis: {str(e)}")
        return jsonify({'error': f'Error en análisis de estacionalidad: {str(e)}'}), 500

@app.route('/api/analysis/enhanced/<file_id>')
def get_enhanced_analysis(file_id):
    """Análisis con datos enriquecidos"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        df = pd.read_csv(file_path)
        
        print(f"🎯 Ejecutando análisis enriquecido para: {file_id}")
        
        # Análisis enriquecido
        enhanced_analysis = analyzer.analyze_enhanced_data(df)
        
        print(f"✅ Análisis enriquecido completado")
        return jsonify(enhanced_analysis)
        
    except Exception as e:
        print(f"💥 Error en get_enhanced_analysis: {str(e)}")
        return jsonify({'error': f'Error en análisis enriquecido: {str(e)}'}), 500

@app.route('/api/analysis/diagnostic/<file_id>')
def get_data_diagnostic(file_id):
    """Diagnóstico completo de calidad de datos"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        print(f"🔍 Ejecutando diagnóstico de datos para: {file_id}")
        
        # Leer datos
        df = pd.read_csv(file_path)
        
        # Generar diagnóstico
        diagnostic = data_processor.detect_data_issues(df)
        
        print(f"✅ Diagnóstico completado: {diagnostic['data_quality']['total_rows']} filas analizadas")
        return jsonify(diagnostic)
        
    except Exception as e:
        print(f"💥 Error en get_data_diagnostic: {str(e)}")
        return jsonify({'error': f'Error en diagnóstico: {str(e)}'}), 500

@app.route('/api/analysis/complete/<file_id>')
def get_complete_analysis(file_id):
    """Análisis completo en una sola llamada"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        print(f"🎯 Iniciando análisis completo para: {file_id}")
        
        # Leer datos
        df = pd.read_csv(file_path)
        
        # Ejecutar todos los análisis
        results = {
            'summary': analyzer.generate_summary(df),
            'products': analyzer.analyze_products(df),
            'geographic': analyzer.analyze_geographic(df),
            'diagnostic': data_processor.detect_data_issues(df)
        }
        
        # Análisis que requieren fechas (solo si existen)
        if 'fecha' in df.columns:
            df_with_dates = df.copy()
            df_with_dates['fecha'] = pd.to_datetime(df_with_dates['fecha'], errors='coerce')
            
            if df_with_dates['fecha'].notna().any():
                results['trends'] = analyzer.analyze_trends(df_with_dates)
                results['seasonality'] = analyzer.analyze_seasonality(df_with_dates)
        
        print(f"✅ Análisis completo terminado para: {file_id}")
        return jsonify(results)
        
    except Exception as e:
        print(f"💥 Error en get_complete_analysis: {str(e)}")
        return jsonify({'error': f'Error en análisis completo: {str(e)}'}), 500

@app.route('/api/export/excel/<file_id>')
def export_to_excel(file_id):
    """Exportar análisis completo a Excel"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.csv")
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        df = pd.read_csv(file_path)
        export_path = os.path.join(STATIC_FOLDER, 'exports', f'reporte_{file_id}.xlsx')
        
        print(f"💾 Exportando a Excel: {file_id}")
        
        # Crear archivo Excel con múltiples hojas
        with pd.ExcelWriter(export_path, engine='openpyxl') as writer:
            # Hoja 1: Datos originales
            df.to_excel(writer, sheet_name='Datos Originales', index=False)
            
            # Hoja 2: Resumen ejecutivo
            summary = analyzer.generate_summary(df)
            summary_data = []
            for key, value in summary.items():
                if key != 'error':
                    summary_data.append({'Métrica': key, 'Valor': value})
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Resumen Ejecutivo', index=False)
            
            # Hoja 3: Top productos
            products = analyzer.analyze_products(df)
            if 'top_products' in products and products['top_products']:
                top_products_df = pd.DataFrame(products['top_products'])
                top_products_df.to_excel(writer, sheet_name='Top Productos', index=False)
            
            # Hoja 4: Diagnóstico
            diagnostic = data_processor.detect_data_issues(df)
            diagnostic_data = []
            for key, value in diagnostic['data_quality'].items():
                diagnostic_data.append({'Indicador': key, 'Valor': value})
            diagnostic_df = pd.DataFrame(diagnostic_data)
            diagnostic_df.to_excel(writer, sheet_name='Diagnóstico', index=False)
        
        print(f"✅ Exportación completada: {export_path}")
        return send_file(
            export_path, 
            as_attachment=True, 
            download_name=f'reporte_ventas_{file_id}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        print(f"💥 Error en export_to_excel: {str(e)}")
        return jsonify({'error': f'Error exportando a Excel: {str(e)}'}), 500

@app.route('/static/charts/<filename>')
def serve_chart(filename):
    """Servir archivos de gráficos generados"""
    try:
        chart_path = os.path.join(STATIC_FOLDER, 'charts', filename)
        if os.path.exists(chart_path):
            return send_file(chart_path)
        else:
            return jsonify({'error': 'Gráfico no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': f'Error sirviendo gráfico: {str(e)}'}), 500

@app.route('/api/files')
def list_files():
    """Listar archivos subidos (para debugging)"""
    try:
        files = []
        for filename in os.listdir(UPLOAD_FOLDER):
            if filename.endswith('.csv'):
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                file_stats = os.stat(file_path)
                files.append({
                    'name': filename,
                    'size_bytes': file_stats.st_size,
                    'size_mb': round(file_stats.st_size / (1024 * 1024), 2),
                    'upload_time': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                    'modified_time': datetime.fromtimestamp(file_stats.st_mtime).isoformat()
                })
        
        return jsonify({
            'total_files': len(files),
            'files': files
        })
    except Exception as e:
        return jsonify({'error': f'Error listando archivos: {str(e)}'}), 500

# Manejo global de errores
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint no encontrado', 'path': request.path}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'error': 'Método no permitido para este endpoint'}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Error interno del servidor'}), 500

@app.errorhandler(Exception)
def handle_exception(error):
    print(f"💥 Excepción no manejada: {str(error)}")
    return jsonify({'error': 'Error interno del servidor'}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 INICIANDO API DE ANÁLISIS DE VENTAS")
    print("=" * 60)
    print("📍 URL Principal: http://127.0.0.1:5000")
    print("📍 Health Check: http://127.0.0.1:5000/api/health")
    print("📍 Frontend debe usar: http://127.0.0.1:5000")
    print("⏹️  Presiona Ctrl+C para detener el servidor")
    print("=" * 60)
    
    # Iniciar servidor Flask
    app.run(
        debug=True, 
        host='127.0.0.1', 
        port=5000,
        threaded=True
    )
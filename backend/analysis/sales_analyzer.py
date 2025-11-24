import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class SalesAnalyzer:
    """
    Clase para análisis de datos de ventas con manejo robusto de errores.
    """
    
    def __init__(self):
        plt.style.use('default')
        sns.set_palette("husl")
        print("✅ SalesAnalyzer inicializado")
    
    def generate_summary(self, df):
        """Generar resumen general de ventas - VERSIÓN SEGURA"""
        try:
            # Verificar que el DataFrame no está vacío
            if len(df) == 0:
                return {
                    'total_ventas': 0,
                    'venta_promedio': 0,
                    'total_transacciones': 0,
                    'productos_unicos': 0,
                    'clientes_unicos': 0,
                    'periodo_analizado': "No hay datos",
                    'dias_analizados': 0,
                    'ventas_por_dia': 0,
                    'error': 'DataFrame vacío'
                }
            
            # Calcular métricas básicas de forma segura
            total_ventas = self._safe_calculation(lambda: df['total_venta'].sum(), 0)
            total_transacciones = len(df)
            venta_promedio = self._safe_calculation(lambda: total_ventas / total_transacciones, 0)
            
            # Productos únicos
            productos_unicos = self._safe_calculation(
                lambda: df['producto'].nunique() if 'producto' in df.columns else 0, 
                0
            )
            
            # Clientes únicos
            clientes_unicos = self._safe_calculation(
                lambda: df['cliente'].nunique() if 'cliente' in df.columns else 0, 
                0
            )
            
            # Manejo SEGURO de fechas
            fecha_min, fecha_max, dias_analizados = self._safe_date_analysis(df)
            
            # Calcular ventas por día
            ventas_por_dia = self._safe_calculation(
                lambda: total_ventas / max(dias_analizados, 1), 
                0
            )
            
            return {
                'total_ventas': round(total_ventas, 2),
                'venta_promedio': round(venta_promedio, 2),
                'total_transacciones': total_transacciones,
                'productos_unicos': productos_unicos,
                'clientes_unicos': clientes_unicos,
                'periodo_analizado': f"{fecha_min} a {fecha_max}",
                'dias_analizados': dias_analizados,
                'ventas_por_dia': round(ventas_por_dia, 2)
            }
            
        except Exception as e:
            print(f"❌ Error en generate_summary: {str(e)}")
            return {'error': f'Error generando resumen: {str(e)}'}
    
    def _safe_date_analysis(self, df):
        """Análisis seguro de fechas"""
        try:
            if 'fecha' not in df.columns:
                return "No disponible", "No disponible", 0
            
            # Filtrar fechas válidas
            valid_dates = df[df['fecha'].notna()]
            
            if len(valid_dates) == 0:
                return "Sin fechas válidas", "Sin fechas válidas", 0
            
            # Asegurar que son datetime
            if not pd.api.types.is_datetime64_any_dtype(valid_dates['fecha']):
                valid_dates = valid_dates.copy()
                valid_dates['fecha'] = pd.to_datetime(valid_dates['fecha'], errors='coerce')
                valid_dates = valid_dates[valid_dates['fecha'].notna()]
            
            if len(valid_dates) == 0:
                return "Formato inválido", "Formato inválido", 0
            
            # Obtener fechas mínima y máxima
            fecha_min = valid_dates['fecha'].min()
            fecha_max = valid_dates['fecha'].max()
            
            # Formatear fechas de forma segura
            try:
                fecha_min_str = fecha_min.strftime('%Y-%m-%d') if hasattr(fecha_min, 'strftime') else str(fecha_min)
                fecha_max_str = fecha_max.strftime('%Y-%m-%d') if hasattr(fecha_max, 'strftime') else str(fecha_max)
            except:
                fecha_min_str = str(fecha_min)
                fecha_max_str = str(fecha_max)
            
            # Calcular días de forma segura
            try:
                dias_analizados = (fecha_max - fecha_min).days + 1
            except:
                dias_analizados = len(valid_dates['fecha'].unique())
            
            return fecha_min_str, fecha_max_str, dias_analizados
            
        except Exception as e:
            print(f"⚠️ Error en análisis de fechas: {e}")
            return "Error", "Error", 0
    
    def _safe_calculation(self, calculation_func, default_value):
        """Ejecutar cálculo de forma segura"""
        try:
            return calculation_func()
        except Exception as e:
            print(f"⚠️ Error en cálculo: {e}")
            return default_value
    
    def analyze_trends(self, df):
        """Analizar tendencias de ventas en el tiempo"""
        try:
            if 'fecha' not in df.columns or 'total_venta' not in df.columns:
                return {'error': 'Datos insuficientes para análisis de tendencias'}
            
            # Verificar que hay fechas válidas
            valid_dates = df[df['fecha'].notna()]
            if len(valid_dates) == 0:
                return {'error': 'No hay fechas válidas para análisis de tendencias'}
            
            # Agrupar ventas por fecha
            df_daily = valid_dates.groupby('fecha')['total_venta'].sum().reset_index()
            
            # Métricas de tendencia
            crecimiento = self._calculate_growth(df_daily)
            dias_pico = self._find_peak_days(df_daily)
            
            return {
                'crecimiento_total': crecimiento['total_growth'],
                'tasa_crecimiento_diaria': crecimiento['daily_growth_rate'],
                'dias_pico_ventas': dias_pico,
                'venta_maxima_diaria': self._safe_calculation(lambda: df_daily['total_venta'].max(), 0),
                'venta_minima_diaria': self._safe_calculation(lambda: df_daily['total_venta'].min(), 0),
                'dias_analizados': len(df_daily),
                'total_dias_con_ventas': len(df_daily)
            }
            
        except Exception as e:
            return {'error': f'Error en análisis de tendencias: {str(e)}'}
    
    def analyze_products(self, df):
        """Analizar desempeño de productos"""
        try:
            if 'producto' not in df.columns or 'total_venta' not in df.columns:
                return {'error': 'Datos insuficientes para análisis de productos'}
            
            # Agrupar por producto
            product_analysis = df.groupby('producto').agg({
                'total_venta': ['sum', 'count', 'mean'],
                'cantidad': 'sum' if 'cantidad' in df.columns else 'count'
            }).round(2)
            
            # Simplificar nombres de columnas
            product_analysis.columns = ['venta_total', 'transacciones', 'venta_promedio', 'cantidad_total']
            product_analysis = product_analysis.reset_index()
            
            # Ordenar y seleccionar top y bottom productos
            top_products = product_analysis.nlargest(10, 'venta_total')
            bottom_products = product_analysis.nsmallest(5, 'venta_total')
            
            return {
                'total_productos': len(product_analysis),
                'top_products': top_products.to_dict('records'),
                'bottom_products': bottom_products.to_dict('records'),
                'producto_mas_vendido': top_products.iloc[0]['producto'] if len(top_products) > 0 else 'N/A',
                'ventas_producto_top': top_products.iloc[0]['venta_total'] if len(top_products) > 0 else 0
            }
            
        except Exception as e:
            return {'error': f'Error en análisis de productos: {str(e)}'}
    
    def analyze_geographic(self, df):
        """Analizar distribución geográfica de ventas"""
        try:
            if 'ciudad' not in df.columns:
                return {'has_geographic_data': False}
            
            geo_analysis = df.groupby('ciudad').agg({
                'total_venta': ['sum', 'count'],
                'cliente': 'nunique' if 'cliente' in df.columns else 'count'
            }).round(2)
            
            geo_analysis.columns = ['venta_total', 'transacciones', 'clientes_unicos']
            geo_analysis = geo_analysis.reset_index()
            
            return {
                'has_geographic_data': True,
                'ciudades_analizadas': len(geo_analysis),
                'ciudad_top_ventas': geo_analysis.nlargest(1, 'venta_total').iloc[0]['ciudad'],
                'ventas_ciudad_top': geo_analysis.nlargest(1, 'venta_total').iloc[0]['venta_total'],
                'distribucion_ciudades': geo_analysis.to_dict('records')
            }
            
        except Exception as e:
            return {'has_geographic_data': False, 'error': str(e)}
    
    def analyze_seasonality(self, df):
        """Analizar patrones de estacionalidad"""
        try:
            if 'fecha' not in df.columns:
                return {'error': 'Se requiere columna de fecha para análisis de estacionalidad'}
            
            # Filtrar fechas válidas
            valid_dates = df[df['fecha'].notna()]
            if len(valid_dates) == 0:
                return {'error': 'No hay fechas válidas para análisis de estacionalidad'}
            
            # Extraer componentes de fecha
            valid_dates = valid_dates.copy()
            valid_dates['mes'] = valid_dates['fecha'].dt.month
            valid_dates['dia_semana'] = valid_dates['fecha'].dt.day_name()
            
            # Agrupar por mes y día de la semana
            monthly_sales = valid_dates.groupby('mes')['total_venta'].sum()
            daily_sales = valid_dates.groupby('dia_semana')['total_venta'].sum()
            
            return {
                'mes_pico': monthly_sales.idxmax() if not monthly_sales.empty else 'N/A',
                'ventas_mes_pico': monthly_sales.max() if not monthly_sales.empty else 0,
                'dia_semana_pico': daily_sales.idxmax() if not daily_sales.empty else 'N/A',
                'ventas_dia_pico': daily_sales.max() if not daily_sales.empty else 0,
                'estacionalidad_mensual': monthly_sales.to_dict(),
                'estacionalidad_diaria': daily_sales.to_dict()
            }
            
        except Exception as e:
            return {'error': f'Error en análisis de estacionalidad: {str(e)}'}
    
    def analyze_enhanced_data(self, df):
        """Análisis con datos enriquecidos"""
        try:
            from .data_processor import DataProcessor
            processor = DataProcessor()
            df_enhanced = processor.enhance_data(df)
            
            analysis = {}
            
            # Análisis por características temporales enriquecidas
            if 'año' in df_enhanced.columns:
                yearly_analysis = df_enhanced.groupby('año').agg({
                    'total_venta': ['sum', 'count', 'mean']
                }).round(2)
                analysis['yearly_trends'] = yearly_analysis.to_dict()
            
            if 'mes' in df_enhanced.columns:
                monthly_analysis = df_enhanced.groupby('mes')['total_venta'].sum()
                analysis['monthly_patterns'] = monthly_analysis.to_dict()
            
            if 'dia_semana' in df_enhanced.columns:
                weekday_analysis = df_enhanced.groupby('dia_semana')['total_venta'].sum()
                analysis['weekday_patterns'] = weekday_analysis.to_dict()
            
            return analysis
            
        except Exception as e:
            return {'error': f'Error en análisis enriquecido: {str(e)}'}
    
    def create_trend_chart(self, df, save_path):
        """Crear gráfico de tendencias de ventas"""
        try:
            plt.figure(figsize=(12, 6))
            
            # Filtrar fechas válidas
            valid_dates = df[df['fecha'].notna()]
            if len(valid_dates) == 0:
                return
            
            daily_sales = valid_dates.groupby('fecha')['total_venta'].sum()
            
            plt.plot(daily_sales.index, daily_sales.values, marker='o', linewidth=2, markersize=4)
            plt.title('Tendencia de Ventas Diarias', fontsize=14, fontweight='bold')
            plt.xlabel('Fecha')
            plt.ylabel('Ventas Totales')
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            print(f"❌ Error creando gráfico de tendencias: {e}")
    
    def create_product_chart(self, df, save_path):
        """Crear gráfico de top productos"""
        try:
            plt.figure(figsize=(10, 8))
            
            product_sales = df.groupby('producto')['total_venta'].sum().nlargest(10)
            
            plt.barh(range(len(product_sales)), product_sales.values)
            plt.yticks(range(len(product_sales)), product_sales.index)
            plt.title('Top 10 Productos por Ventas', fontsize=14, fontweight='bold')
            plt.xlabel('Ventas Totales')
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            print(f"❌ Error creando gráfico de productos: {e}")
    
    def create_geographic_chart(self, df, save_path):
        """Crear gráfico de distribución geográfica"""
        try:
            plt.figure(figsize=(10, 6))
            
            city_sales = df.groupby('ciudad')['total_venta'].sum().nlargest(10)
            
            plt.bar(range(len(city_sales)), city_sales.values)
            plt.xticks(range(len(city_sales)), city_sales.index, rotation=45)
            plt.title('Ventas por Ciudad', fontsize=14, fontweight='bold')
            plt.ylabel('Ventas Totales')
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            print(f"❌ Error creando gráfico geográfico: {e}")
    
    def create_seasonality_chart(self, df, save_path):
        """Crear gráfico de estacionalidad"""
        try:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
            
            # Filtrar fechas válidas
            valid_dates = df[df['fecha'].notna()]
            if len(valid_dates) == 0:
                return
            
            # Mensual
            valid_dates = valid_dates.copy()
            valid_dates['mes'] = valid_dates['fecha'].dt.month
            monthly_sales = valid_dates.groupby('mes')['total_venta'].sum()
            
            ax1.bar(monthly_sales.index, monthly_sales.values)
            ax1.set_title('Ventas por Mes')
            ax1.set_xlabel('Mes')
            ax1.set_ylabel('Ventas Totales')
            
            # Diario
            valid_dates['dia_semana'] = valid_dates['fecha'].dt.day_name()
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            daily_sales = valid_dates.groupby('dia_semana')['total_venta'].sum().reindex(day_order)
            
            ax2.bar(range(len(daily_sales)), daily_sales.values)
            ax2.set_title('Ventas por Día de la Semana')
            ax2.set_xlabel('Día de la Semana')
            ax2.set_ylabel('Ventas Totales')
            ax2.set_xticks(range(len(daily_sales)))
            ax2.set_xticklabels(['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'])
            
            plt.tight_layout()
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            print(f"❌ Error creando gráfico de estacionalidad: {e}")
    
    def _calculate_growth(self, df_daily):
        """Calcular crecimiento de ventas"""
        if len(df_daily) < 2:
            return {'total_growth': 0, 'daily_growth_rate': 0}
        
        try:
            first_day = df_daily.iloc[0]['total_venta']
            last_day = df_daily.iloc[-1]['total_venta']
            
            total_growth = ((last_day - first_day) / first_day * 100) if first_day > 0 else 0
            daily_growth_rate = total_growth / len(df_daily)
            
            return {
                'total_growth': round(total_growth, 2),
                'daily_growth_rate': round(daily_growth_rate, 2)
            }
        except:
            return {'total_growth': 0, 'daily_growth_rate': 0}
    
    def _find_peak_days(self, df_daily):
        """Encontrar días pico de ventas"""
        if len(df_daily) == 0:
            return []
        
        try:
            threshold = df_daily['total_venta'].quantile(0.8)  # Top 20%
            peak_days = df_daily[df_daily['total_venta'] >= threshold]
            
            # Formatear fechas de forma segura
            formatted_days = []
            for _, row in peak_days.iterrows():
                try:
                    fecha_str = row['fecha'].strftime('%Y-%m-%d') if hasattr(row['fecha'], 'strftime') else str(row['fecha'])
                    formatted_days.append({
                        'fecha': fecha_str,
                        'total_venta': round(row['total_venta'], 2)
                    })
                except:
                    continue
            
            return formatted_days
        except:
            return []
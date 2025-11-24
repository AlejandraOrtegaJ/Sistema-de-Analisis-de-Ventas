import pandas as pd
import numpy as np
from datetime import datetime
import re

class DataProcessor:
    """
    Clase para procesamiento y limpieza de datos de ventas.
    """
    
    def __init__(self):
        self.date_formats = [
            '%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', 
            '%d-%m-%Y', '%Y/%m/%d', '%d.%m.%Y',
            '%Y-%m-%d %H:%M:%S', '%d/%m/%Y %H:%M',
            '%m/%d/%y', '%d-%m-%y', '%y-%m-%d'
        ]
    
    def clean_sales_data(self, df):
        """
        Limpia y estandariza un DataFrame de ventas.
        """
        try:
            # Hacer una copia para no modificar el original
            df_clean = df.copy()
            
            # 1. Estandarizar nombres de columnas
            df_clean = self._standardize_column_names(df_clean)
            
            # 2. Limpiar y convertir fechas
            df_clean = self._clean_dates(df_clean)
            
            # 3. Limpiar y convertir valores monetarios
            df_clean = self._clean_monetary_values(df_clean)
            
            # 4. Limpiar textos (productos, categorías, etc.)
            df_clean = self._clean_text_columns(df_clean)
            
            # 5. Calcular total_venta si no existe
            df_clean = self._calculate_missing_totals(df_clean)
            
            # 6. Eliminar filas con datos críticos faltantes
            df_clean = self._remove_invalid_rows(df_clean)
            
            # 7. Ordenar por fecha si existe
            if 'fecha' in df_clean.columns and len(df_clean) > 0:
                df_clean = df_clean.sort_values('fecha')
            
            return df_clean
            
        except Exception as e:
            raise Exception(f"Error en limpieza de datos: {str(e)}")
    
    def _clean_dates(self, df):
        """Limpia y convierte columnas de fecha - VERSIÓN MEJORADA"""
        if 'fecha' not in df.columns:
            return df
        
        print("🔧 Procesando fechas...")
        
        # Intentar conversión directa con pandas primero (más robusta)
        try:
            df['fecha'] = pd.to_datetime(df['fecha'], errors='coerce', infer_datetime_format=True)
        except Exception as e:
            print(f"⚠️ Error en conversión pandas: {e}")
            # Si falla, intentar manualmente
            df['fecha'] = df['fecha'].apply(self._parse_date_manual)
        
        # Verificar resultados
        valid_dates = df['fecha'].notna().sum()
        total_dates = len(df)
        print(f"📅 Fechas válidas: {valid_dates}/{total_dates}")
        
        return df
    
    def _parse_date_manual(self, date_str):
        """Parseo manual de fechas como fallback"""
        if pd.isna(date_str) or date_str in ['', 'NaT', 'NaN', 'None', 'NULL']:
            return pd.NaT
            
        # Si ya es datetime, retornar directamente
        if isinstance(date_str, (pd.Timestamp, datetime)):
            return date_str
            
        date_str = str(date_str).strip()
        
        # Intentar cada formato
        for fmt in self.date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # Último intento con pandas
        try:
            return pd.to_datetime(date_str, errors='coerce')
        except:
            return pd.NaT

    def _standardize_column_names(self, df):
        """Estandariza nombres de columnas a formato snake_case"""
        column_mapping = {}
        
        for col in df.columns:
            clean_col = str(col).strip().lower()
            clean_col = re.sub(r'[^\w]', '_', clean_col)
            clean_col = re.sub(r'_+', '_', clean_col)
            clean_col = clean_col.strip('_')
            
            common_mappings = {
                'fecha_venta': 'fecha',
                'fecha_de_venta': 'fecha',
                'product': 'producto',
                'item': 'producto',
                'categoria': 'categoria',
                'category': 'categoria',
                'cant': 'cantidad',
                'qty': 'cantidad',
                'quantity': 'cantidad',
                'precio': 'precio_unitario',
                'price': 'precio_unitario',
                'unit_price': 'precio_unitario',
                'total': 'total_venta',
                'total_sale': 'total_venta',
                'amount': 'total_venta',
                'client': 'cliente',
                'customer': 'cliente',
                'city': 'ciudad',
                'location': 'ciudad'
            }
            
            clean_col = common_mappings.get(clean_col, clean_col)
            column_mapping[col] = clean_col
        
        return df.rename(columns=column_mapping)
    
    def _clean_monetary_values(self, df):
        """Limpia y convierte valores monetarios"""
        monetary_columns = ['precio_unitario', 'total_venta']
        
        for col in monetary_columns:
            if col in df.columns:
                # Convertir a string, limpiar y luego a numérico
                df[col] = df[col].astype(str).str.replace(r'[^\d.,-]', '', regex=True)
                df[col] = df[col].str.replace(',', '.')
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def _clean_text_columns(self, df):
        """Limpia columnas de texto"""
        text_columns = ['producto', 'categoria', 'cliente', 'ciudad']
        
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
                # Solo capitalizar si no está vacío
                df[col] = df[col].apply(lambda x: x.title() if x and x not in ['', 'nan', 'None'] else x)
                df[col] = df[col].replace(['Nan', 'None', 'NaN', ''], np.nan)
        
        return df
    
    def _calculate_missing_totals(self, df):
        """Calcula total_venta si no existe pero hay precio y cantidad"""
        if 'total_venta' not in df.columns and 'precio_unitario' in df.columns and 'cantidad' in df.columns:
            df['total_venta'] = df['precio_unitario'] * df['cantidad']
        
        return df
    
    def _remove_invalid_rows(self, df):
        """Elimina filas con datos críticos faltantes o inválidos"""
        if len(df) == 0:
            return df
            
        valid_mask = pd.Series([True] * len(df))
        
        # Producto es requerido
        if 'producto' in df.columns:
            valid_mask &= df['producto'].notna()
            valid_mask &= (df['producto'] != '')
            valid_mask &= (df['producto'] != 'nan')
        
        # Total venta es requerido y debe ser positivo
        if 'total_venta' in df.columns:
            valid_mask &= df['total_venta'].notna()
            valid_mask &= (df['total_venta'] > 0)
        
        print(f"📊 Filas válidas: {valid_mask.sum()}/{len(df)}")
        return df[valid_mask].reset_index(drop=True)
    
    def detect_data_issues(self, df):
        """
        Detecta y reporta problemas comunes en los datos - VERSIÓN SEGURA
        """
        issues = {
            'missing_values': {},
            'invalid_values': {},
            'data_quality': {},
            'warnings': []
        }
        
        if len(df) == 0:
            issues['warnings'].append('El DataFrame está vacío')
            return issues
        
        # Verificar valores faltantes
        for col in df.columns:
            missing_count = df[col].isna().sum()
            if missing_count > 0:
                issues['missing_values'][col] = {
                    'count': missing_count,
                    'percentage': round((missing_count / len(df)) * 100, 2)
                }
        
        # Verificar valores inválidos en columnas numéricas
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if col in df.columns:
                negative_count = (df[col] < 0).sum()
                zero_count = (df[col] == 0).sum()
                
                if negative_count > 0:
                    issues['invalid_values'][f'{col}_negatives'] = negative_count
                if zero_count > 0 and col in ['total_venta', 'cantidad']:
                    issues['invalid_values'][f'{col}_zeros'] = zero_count
        
        # Métricas de calidad general - VERSIÓN SEGURA
        issues['data_quality'] = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'date_range': 'No disponible',
            'total_sales': 0
        }
        
        # Calcular ventas totales de forma segura
        if 'total_venta' in df.columns:
            try:
                total_sales = df['total_venta'].sum()
                issues['data_quality']['total_sales'] = round(total_sales, 2)
            except:
                issues['data_quality']['total_sales'] = 0
        
        # Manejo de fechas SEGURO
        if 'fecha' in df.columns:
            try:
                # Filtrar solo fechas válidas
                valid_dates = df[df['fecha'].notna()]
                
                if len(valid_dates) > 0:
                    # Asegurarse de que son objetos datetime
                    fecha_min = valid_dates['fecha'].min()
                    fecha_max = valid_dates['fecha'].max()
                    
                    # Verificar que tienen el método strftime
                    if hasattr(fecha_min, 'strftime') and hasattr(fecha_max, 'strftime'):
                        date_range = {
                            'start': fecha_min.strftime('%Y-%m-%d'),
                            'end': fecha_max.strftime('%Y-%m-%d')
                        }
                    else:
                        # Si no tienen strftime, convertir a string directamente
                        date_range = {
                            'start': str(fecha_min),
                            'end': str(fecha_max)
                        }
                    
                    issues['data_quality']['date_range'] = date_range
                else:
                    issues['data_quality']['date_range'] = 'No hay fechas válidas'
                    
            except Exception as e:
                issues['warnings'].append(f'Error procesando fechas: {str(e)}')
                issues['data_quality']['date_range'] = f'Error: {str(e)}'
        
        return issues
    
    def enhance_data(self, df):
        """
        Enriquece los datos con información adicional para análisis.
        """
        if len(df) == 0:
            return df
            
        df_enhanced = df.copy()
        
        # Agregar información temporal si hay fecha y son válidas
        if 'fecha' in df_enhanced.columns and df_enhanced['fecha'].notna().any():
            try:
                # Verificar que las fechas son del tipo correcto
                if pd.api.types.is_datetime64_any_dtype(df_enhanced['fecha']):
                    df_enhanced['año'] = df_enhanced['fecha'].dt.year
                    df_enhanced['mes'] = df_enhanced['fecha'].dt.month
                    df_enhanced['dia_semana'] = df_enhanced['fecha'].dt.day_name()
                    df_enhanced['trimestre'] = df_enhanced['fecha'].dt.quarter
                    df_enhanced['semana_año'] = df_enhanced['fecha'].dt.isocalendar().week
            except Exception as e:
                print(f"⚠️ Error enriqueciendo datos temporales: {e}")
        
        return df_enhanced
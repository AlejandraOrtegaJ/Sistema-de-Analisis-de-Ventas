import pandas as pd
import os
import uuid
from datetime import datetime

class FileHandler:
    def __init__(self):
        self.supported_formats = ['.csv', '.xlsx', '.xls']
    
    def process_uploaded_file(self, file, upload_folder):
        """Procesar archivo subido y validar estructura"""
        try:
            # Validar extensión
            file_ext = os.path.splitext(file.filename)[1].lower()
            if file_ext not in self.supported_formats:
                return {'success': False, 'error': 'Formato no soportado. Use CSV o Excel.'}
            
            # Generar ID único para el archivo
            file_id = str(uuid.uuid4())
            filename = f"{file_id}{file_ext}"
            file_path = os.path.join(upload_folder, filename)
            
            # Guardar archivo temporal
            file.save(file_path)
            
            # Leer archivo según formato
            if file_ext == '.csv':
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                df = pd.read_excel(file_path)
            
            # Validar columnas mínimas requeridas
            validation_result = self._validate_dataframe(df)
            if not validation_result['valid']:
                os.remove(file_path)
                return {'success': False, 'error': validation_result['error']}
            
            # Guardar como CSV estandarizado
            csv_path = os.path.join(upload_folder, f"{file_id}.csv")
            df.to_csv(csv_path, index=False)
            
            # Limpiar archivo original
            if file_path != csv_path:
                os.remove(file_path)
            
            # Generar preview
            preview = df.head(10).to_dict('records')
            columns = df.columns.tolist()
            
            return {
                'success': True,
                'file_id': file_id,
                'columns': columns,
                'preview': preview,
                'row_count': len(df)
            }
            
        except Exception as e:
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            return {'success': False, 'error': f'Error procesando archivo: {str(e)}'}
    
    def _validate_dataframe(self, df):
        """Validar estructura del DataFrame"""
        if df.empty:
            return {'valid': False, 'error': 'El archivo está vacío'}
        
        # Verificar columnas mínimas
        if 'producto' not in df.columns:
            return {'valid': False, 'error': 'Se requiere columna "producto"'}
        
        if 'total_venta' not in df.columns and 'precio_unitario' not in df.columns:
            return {'valid': False, 'error': 'Se requiere columna "total_venta" o "precio_unitario" y "cantidad"'}
        
        # Si no hay total_venta, calcularla
        if 'total_venta' not in df.columns and 'precio_unitario' in df.columns and 'cantidad' in df.columns:
            df['total_venta'] = df['precio_unitario'] * df['cantidad']
        
        # Validar que total_venta sea numérica
        try:
            df['total_venta'] = pd.to_numeric(df['total_venta'])
        except:
            return {'valid': False, 'error': 'La columna "total_venta" debe contener valores numéricos'}
        
        return {'valid': True}
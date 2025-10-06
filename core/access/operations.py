from django.db.backends.base.operations import BaseDatabaseOperations
import re

class DatabaseOperations(BaseDatabaseOperations):
    """Operaciones de base de datos para Access"""
    
    compiler_module = "core.access.compiler"
    
    def quote_name(self, name):
        """Envolver nombres de campos/tablas para Access"""
        if ' ' in name or any(c in name for c in ['-', '.', '(', ')', '#']):
            return f'[{name}]'
        return name
    
    def lookup_cast(self, lookup_type, internal_type=None):
        """Manejo de casting para lookups en Access"""
        # Access usa ? en lugar de %s, así que devolvemos directamente
        return '%s'
    
    def last_insert_id(self, cursor, table_name, pk_name):
        """Obtener el último ID insertado"""
        cursor.execute("SELECT @@IDENTITY")
        return cursor.fetchone()[0]
        

    def limit_offset_sql(self, low_mark, high_mark):
        """Generar SQL para LIMIT/OFFSET en Access"""

        if high_mark is not None:
            if low_mark:
                # Access no soporta OFFSET directamente
                return f"TOP {high_mark - low_mark}"
            else:
                return f"TOP {high_mark}"
        return None

    def sql_table_creation_suffix(self):
        """Sufijo para creación de tablas"""
        return ""
    
    def date_extract_sql(self, lookup_type, field_name):
        """Extraer partes de fecha en Access"""
        if lookup_type == 'week_day':
            return f"WEEKDAY({field_name})"
        elif lookup_type == 'week':
            return f"DATEPART('ww', {field_name})"
        elif lookup_type == 'year':
            return f"YEAR({field_name})"
        elif lookup_type == 'month':
            return f"MONTH({field_name})"
        elif lookup_type == 'day':
            return f"DAY({field_name})"
        elif lookup_type == 'hour':
            return f"HOUR({field_name})"
        elif lookup_type == 'minute':
            return f"MINUTE({field_name})"
        elif lookup_type == 'second':
            return f"SECOND({field_name})"
        else:
            return f"DATEPART('{lookup_type}', {field_name})"
    
    def datetime_extract_sql(self, lookup_type, field_name, tzname):
        """Extraer partes de datetime en Access"""
        return self.date_extract_sql(lookup_type, field_name)
    
    def convert_durationfield_value(self, value, expression, connection):
        """Convertir valores de duración"""
        if value is not None:
            return value.total_seconds()
        return value
    
    def adapt_datetimefield_value(self, value):
        """Adaptar valores de datetime"""
        if value is None:
            return None
        return value.isoformat()
    
    def adapt_timefield_value(self, value):
        """Adaptar valores de time"""
        if value is None:
            return None
        return value.isoformat()
    
    def format_for_duration_arithmetic(self, sql):
        """Formatear para aritmética de duración"""
        return f"CDBL({sql})"
    
    def date_trunc_sql(self, lookup_type, field_name, tzname=None):
        """Truncar fechas en Access"""
        if lookup_type == 'year':
            return f"DATESERIAL(YEAR({field_name}), 1, 1)"
        elif lookup_type == 'month':
            return f"DATESERIAL(YEAR({field_name}), MONTH({field_name}), 1)"
        elif lookup_type == 'day':
            return f"DATEVALUE({field_name})"
        else:
            return f"DATEVALUE({field_name})"
    
    def datetime_trunc_sql(self, lookup_type, field_name, tzname):
        """Truncar datetime en Access"""
        return self.date_trunc_sql(lookup_type, field_name, tzname)
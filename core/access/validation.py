from django.db.backends.base.validation import BaseDatabaseValidation
from django.core import checks


class DatabaseValidation(BaseDatabaseValidation):
    """Validación de base de datos para Access"""
    
    def check_field_type(self, field, field_type):
        """Verificar tipo de campo"""
        errors = []
        
        # Verificar tipos no soportados
        if field_type in ('JSONField', 'ArrayField', 'HStoreField'):
            errors.append(
                checks.Error(
                    f'{field_type} is not supported in Access',
                    obj=field,
                    id='access.E001',
                )
            )
        
        # Verificar longitud máxima de texto
        if field_type == 'CharField' and hasattr(field, 'max_length'):
            if field.max_length and field.max_length > 255:
                errors.append(
                    checks.Warning(
                        f'CharField max_length ({field.max_length}) exceeds '
                        'Access TEXT field limit (255). Consider using TextField.',
                        obj=field,
                        id='access.W001',
                    )
                )
        
        return errors
    
    def check(self, **kwargs):
        """Verificaciones adicionales"""
        errors = super().check(**kwargs)
        
        # Verificar que pyodbc esté disponible
        try:
            import pyodbc
        except ImportError:
            errors.append(
                checks.Error(
                    'pyodbc is required for Access database backend',
                    id='access.E002',
                )
            )
        
        return errors


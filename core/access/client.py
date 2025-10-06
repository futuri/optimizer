from django.db.backends.base.client import BaseDatabaseClient


class DatabaseClient(BaseDatabaseClient):
    """Cliente de base de datos para Access"""
    
    executable_name = 'msaccess'
    
    def runshell(self, parameters):
        """Ejecutar shell de Access (no disponible)"""
        raise NotImplementedError(
            "Access doesn't support a command-line interface."
        )


# core/access/creation.py
from django.db.backends.base.creation import BaseDatabaseCreation
from django.db.backends.utils import strip_quotes


class DatabaseCreation(BaseDatabaseCreation):
    """Creación de base de datos para Access"""
    
    def _create_test_db(self, verbosity, autoclobber, keepdb=False):
        """Crear base de datos de prueba"""
        # Access no soporta creación programática de bases de datos
        # Se debe crear manualmente
        test_database_name = self._get_test_db_name()
        
        if verbosity >= 1:
            print(f"Creating test database '{test_database_name}'...")
        
        # Aquí podrías implementar lógica para copiar una base de datos plantilla
        # o crear una nueva usando COM automation
        
        return test_database_name
    
    def _destroy_test_db(self, test_database_name, verbosity):
        """Destruir base de datos de prueba"""
        import os
        
        if verbosity >= 1:
            print(f"Destroying test database '{test_database_name}'...")
        
        try:
            if os.path.exists(test_database_name):
                os.remove(test_database_name)
        except OSError:
            pass
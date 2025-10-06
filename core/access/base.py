import pyodbc
from django.db.backends.base.base import BaseDatabaseWrapper
from django.db.backends.base.validation import BaseDatabaseValidation
from django.db.backends.base.features import BaseDatabaseFeatures
from django.db.backends.base.operations import BaseDatabaseOperations
from django.db.backends.base.client import BaseDatabaseClient
from django.db.backends.base.creation import BaseDatabaseCreation
from django.db.backends.base.introspection import BaseDatabaseIntrospection
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.core.exceptions import ImproperlyConfigured
from django.db import IntegrityError, DatabaseError
from django.utils.functional import cached_property
import warnings

# Importar módulos específicos
from .client import DatabaseClient
from .creation import DatabaseCreation
from .features import DatabaseFeatures
from .introspection import DatabaseIntrospection
from .operations import DatabaseOperations
from .schema import DatabaseSchemaEditor
from .validation import DatabaseValidation


class DatabaseWrapper(BaseDatabaseWrapper):
    vendor = 'access'
    display_name = 'Microsoft Access'
    pyodbc.paramstyle = 'qmark'
    # Definir clases de componentes
    client_class = DatabaseClient
    creation_class = DatabaseCreation
    features_class = DatabaseFeatures
    introspection_class = DatabaseIntrospection
    ops_class = DatabaseOperations
    validation_class = DatabaseValidation
    
    # Mapeo de tipos de datos
    data_types = {
        'AutoField': 'AUTOINCREMENT',
        'BigAutoField': 'AUTOINCREMENT',
        'BinaryField': 'LONGBINARY',
        'BooleanField': 'YESNO',
        'CharField': 'TEXT(%(max_length)s)',
        'DateField': 'DATETIME',
        'DateTimeField': 'DATETIME',
        'DecimalField': 'CURRENCY',
        'DurationField': 'DOUBLE',
        'FileField': 'TEXT(%(max_length)s)',
        'FilePathField': 'TEXT(%(max_length)s)',
        'FloatField': 'DOUBLE',
        'IntegerField': 'INTEGER',
        'BigIntegerField': 'LONG',
        'IPAddressField': 'TEXT(15)',
        'GenericIPAddressField': 'TEXT(39)',
        'NullBooleanField': 'YESNO',
        'OneToOneField': 'INTEGER',
        'PositiveIntegerField': 'INTEGER',
        'PositiveSmallIntegerField': 'INTEGER',
        'SlugField': 'TEXT(%(max_length)s)',
        'SmallIntegerField': 'INTEGER',
        'TextField': 'MEMO',
        'TimeField': 'DATETIME',
        'URLField': 'TEXT(%(max_length)s)',
        'UUIDField': 'TEXT(32)',
        'JSONField': 'MEMO',
    }
    
    data_type_check_constraints = {
        'PositiveIntegerField': '[%(column)s] >= 0',
        'PositiveSmallIntegerField': '[%(column)s] >= 0',
    }
    
    operators = {
        'exact': '= %s',
        'iexact': 'LIKE %s',
        'contains': 'LIKE %s',
        'icontains': 'LIKE %s',
        'regex': 'LIKE %s',
        'iregex': 'LIKE %s',
        'gt': '> %s',
        'gte': '>= %s',
        'lt': '< %s',
        'lte': '<= %s',
        'startswith': 'LIKE %s',
        'endswith': 'LIKE %s',
        'istartswith': 'LIKE %s',
        'iendswith': 'LIKE %s',
    }

    Database = pyodbc

    def __init__(self, *args, **kwargs):
        super(DatabaseWrapper, self).__init__(*args, **kwargs)

    def get_connection_params(self):
        """Obtener parámetros de conexión para Access"""
        settings_dict = self.settings_dict
        
        if not settings_dict['NAME']:
            raise ImproperlyConfigured(
                "settings.DATABASES is improperly configured. "
                "Please supply the NAME value."
            )
        
        params = {
            'database': settings_dict['NAME'],
            'user': settings_dict.get('USER', ''),
            'password': settings_dict.get('PASSWORD', ''),
        }
        
        # Construir connection string para Access
        conn_str_parts = [
            "Driver={Microsoft Access Driver (*.mdb, *.accdb)}",
            f"Dbq={params['database']}",
        ]
        
        if params['user']:
            conn_str_parts.append(f"Uid={params['user']}")
        if params['password']:
            conn_str_parts.append(f"Pwd={params['password']}")
            
        params['connection_string'] = ';'.join(conn_str_parts)
        return params

    def get_new_connection(self, conn_params):
        """Crear nueva conexión a Access"""
        try:
            connection = pyodbc.connect(
                conn_params['connection_string'],
                autocommit=True
            )
            return connection
        except pyodbc.Error as e:
            raise DatabaseError(f"Error connecting to Access database: {e}")

    def init_connection_state(self):
        """Inicializar estado de conexión"""
        pass

    def create_cursor(self, name=None):
        """Crear cursor para ejecutar consultas"""
        return self.connection.cursor()
    
    def _set_autocommit(self, autocommit):
        """Configurar autocommit"""
        self.connection.autocommit = autocommit
    
    def _start_transaction_under_autocommit(self):
        """Iniciar transacción bajo autocommit"""
        self.connection.autocommit = False
    
    def _commit(self):
        """Confirmar transacción"""
        try:
            self.connection.commit()
        except pyodbc.Error as e:
            raise DatabaseError(f"Error committing transaction: {e}")
    
    def _rollback(self):
        """Revertir transacción"""
        try:
            self.connection.rollback()
        except pyodbc.Error as e:
            raise DatabaseError(f"Error rolling back transaction: {e}")
    
    def _close(self):
        """Cerrar conexión"""
        if self.connection:
            self.connection.close()
    
    @cached_property
    def mysql_server_info(self):
        """Información del servidor (compatibilidad)"""
        return 'Access'
    
    def is_usable(self):
        """Verificar si la conexión es utilizable"""
        try:
            self.connection.execute("SELECT 1")
            return True
        except:
            return False
    
    def schema_editor(self, collect_sql=False, atomic=True):
        """Obtener editor de esquema"""
        return DatabaseSchemaEditor(self, collect_sql, atomic)
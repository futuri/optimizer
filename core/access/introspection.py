#from django.db.backends.base.introspection import BaseDatabaseIntrospection, TableInfo, FieldInfo
from django.db.backends.base.introspection import BaseDatabaseIntrospection, TableInfo, FieldInfo

from collections import namedtuple
import re


class DatabaseIntrospection(BaseDatabaseIntrospection):
    """Introspección de base de datos para Access"""
    
    # Mapeo de tipos de Access a tipos de Django
    data_types_reverse = {
        'INTEGER': 'IntegerField',
        'LONG': 'BigIntegerField', 
        'AUTOINCREMENT': 'AutoField',
        'YESNO': 'BooleanField',
        'TEXT': 'CharField',
        'MEMO': 'TextField',
        'DATE': 'DateField',
        'DATETIME': 'DateTimeField',
        'TIME': 'TimeField',
        'DOUBLE': 'FloatField',
        'DECIMAL': 'DecimalField',
        'CURRENCY': 'DecimalField',
        'OLEOBJECT': 'BinaryField',
    }
    
    def get_table_list(self, cursor):
        """Obtener lista de tablas"""
        tables = []
        
        try:
            # Primero intentar con MSysObjects (solo funciona en Windows con Access completo)
            cursor.execute("""
                SELECT Name FROM MSysObjects 
                WHERE Type = 1 AND Flags = 0 AND Name NOT LIKE 'MSys%'
            """)
            
            for row in cursor.fetchall():
                tables.append(TableInfo(row[0], 't'))
                
        except Exception:
            # Si MSysObjects no está disponible, usar métodos alternativos
            try:
                # Método alternativo: usar catálogo ODBC
                for table_info in cursor.tables(tableType='TABLE'):
                    table_name = table_info.table_name
                    if not table_name.startswith('MSys'):
                        tables.append(TableInfo(table_name, 't'))
            except Exception:
                # Último recurso: intentar con información del esquema
                try:
                    cursor.execute("SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'")
                    for row in cursor.fetchall():
                        tables.append(TableInfo(row[2], 't'))  # TABLE_NAME está en la columna 2
                except Exception:
                    # Si nada funciona, devolver lista vacía
                    pass
        
        return tables
    
    def get_table_description(self, cursor, table_name):
        """Obtener descripción de tabla"""
        try:
            # Intentar con MSysColumns primero
            cursor.execute(f"""
                SELECT 
                    MSysObjects.Name as TableName,
                    MSysObjects.Id as TableId
                FROM MSysObjects 
                WHERE MSysObjects.Name = '{table_name}' AND MSysObjects.Type = 1
            """)
            
            table_info = cursor.fetchone()
            if not table_info:
                raise Exception(f"Table {table_name} not found")
            
            table_id = table_info[1]
            
            # Obtener información de campos
            cursor.execute(f"""
                SELECT 
                    Name,
                    Type,
                    Size,
                    Attributes
                FROM MSysColumns 
                WHERE ObjectId = {table_id}
                ORDER BY Order
            """)
            
            fields = []
            for row in cursor.fetchall():
                field_name = row[0]
                field_type = self._get_field_type(row[1])
                field_size = row[2]
                field_attrs = row[3]
                field_size, field_attrs = row[2], row[3]
                
                # Determinar si es nullable
                null_ok = not bool(field_attrs & 0x02)  # Required field flag
                
                # Determinar si es primary key
                is_pk = bool(field_attrs & 0x01)  # AutoIncrement flag
                
                fields.append(FieldInfo(
                    name=field_name,
                    type_code=field_type,
                    display_size=field_size,
                    internal_size=field_size,
                    precision=None,
                    scale=None,
                    null_ok=null_ok,
                    default=None,
                    collation=None,
                    #is_autofield=is_pk,
                    #is_pk=is_pk,
                    #comment=None
                ))

                if is_pk:
                    fields[-1].primary_key = True

            return fields

        except Exception:
            # Método alternativo usando información de columnas ODBC
            print("Método alternativo usando información de columnas ODBC")
            try:
                columns = cursor.columns(table=table_name)
                fields = []

                for column in columns:
                    field_name = column.column_name
                    field_type = self._get_field_type_from_sql_type(column.data_type)
                    field_size = column.column_size
                    null_ok = column.nullable == 1
                    is_pk = False  # No podemos determinar esto fácilmente

                    fields.append(FieldInfo(
                        name=field_name,
                        type_code=field_type,
                        display_size=field_size,
                        internal_size=field_size,
                        precision=getattr(column, 'decimal_digits', None),
                        scale=getattr(column, 'decimal_digits', None),
                        null_ok=null_ok,
                        default=None,
                        collation=None,
                        #is_autofield=is_pk,
                        #is_pk=is_pk,
                        #comment=None
                    ))
                
                return fields
                
            except Exception as e:
                # Si todo falla, hacer una consulta simple para obtener al menos las columnas
                cursor.execute(f"SELECT * FROM [{table_name}] WHERE 1=0")
                
                fields = []
                for i, desc in enumerate(cursor.description):
                    field_name = desc[0]
                    field_type = self._get_field_type_from_sql_type(desc[1])
                    field_size = desc[2] if len(desc) > 2 else None
                    
                    fields.append(FieldInfo(
                        name=field_name,
                        type_code=field_type,
                        display_size=field_size,
                        internal_size=field_size,
                        precision=None,
                        scale=None,
                        null_ok=True,  # Asumimos que puede ser NULL
                        default=None,
                        collation=None,
                        is_autofield=False,
                        is_pk=False,
                        comment=None
                    ))
                
                return fields
    
    def _get_field_type_from_sql_type(self, sql_type):
        """Convertir tipo SQL a código de tipo"""
        # Mapeo de tipos SQL estándar a tipos de Access
        if hasattr(sql_type, 'value'):
            sql_type = sql_type.value
            
        type_map = {
            -7: 'YESNO',     # SQL_BIT
            -6: 'INTEGER',   # SQL_TINYINT
            5: 'INTEGER',    # SQL_SMALLINT
            4: 'LONG',       # SQL_INTEGER
            -5: 'LONG',      # SQL_BIGINT
            6: 'DOUBLE',     # SQL_FLOAT
            7: 'DOUBLE',     # SQL_REAL
            8: 'DOUBLE',     # SQL_DOUBLE
            2: 'DECIMAL',    # SQL_NUMERIC
            3: 'DECIMAL',    # SQL_DECIMAL
            1: 'TEXT',       # SQL_CHAR
            12: 'TEXT',      # SQL_VARCHAR
            -1: 'MEMO',      # SQL_LONGVARCHAR
            9: 'DATE',       # SQL_TYPE_DATE
            10: 'TIME',      # SQL_TYPE_TIME
            11: 'DATETIME',  # SQL_TYPE_TIMESTAMP
            93: 'DATETIME',  # SQL_TIMESTAMP
            -2: 'BINARY',    # SQL_BINARY
            -3: 'BINARY',    # SQL_VARBINARY
            -4: 'OLEOBJECT', # SQL_LONGVARBINARY
        }
        
        return type_map.get(sql_type, 'TEXT')
    
    def _get_field_type(self, access_type):
        """Convertir tipo de Access a código de tipo"""
        type_map = {
            1: 'YESNO',      # Boolean
            2: 'INTEGER',    # Byte
            3: 'INTEGER',    # Integer
            4: 'LONG',       # Long
            5: 'CURRENCY',   # Currency
            6: 'DOUBLE',     # Single
            7: 'DOUBLE',     # Double
            8: 'DATETIME',   # DateTime
            9: 'BINARY',     # Binary
            10: 'TEXT',      # Text
            11: 'OLEOBJECT', # OLE Object
            12: 'MEMO',      # Memo
            15: 'GUID',      # GUID
            16: 'DECIMAL',   # Decimal
        }
        
        return type_map.get(access_type, 'TEXT')
    
    def get_relations(self, cursor, table_name):
        """Obtener relaciones de tabla"""
        relations = {}
        
        # Access no tiene una forma estándar de obtener relaciones via SQL
        # Esto requeriría usar DAO/ADO para acceder a las relaciones
        # Por ahora retornamos un diccionario vacío
        
        return relations
    
    def get_key_columns(self, cursor, table_name):
        """Obtener columnas clave"""
        # Similar a get_relations, esto requiere DAO/ADO
        return []
    
    def get_indexes(self, cursor, table_name):
        """Obtener índices de tabla"""
        # Requiere acceso a MSysIndexes
        indexes = {}
        
        try:
            cursor.execute(f"""
                SELECT 
                    i.Name as IndexName,
                    i.Unique,
                    i.Primary,
                    c.Name as ColumnName
                FROM 
                    (MSysIndexes i 
                    INNER JOIN MSysObjects o ON i.ForeignName = o.Name)
                    INNER JOIN MSysColumns c ON i.ColName = c.Name
                WHERE 
                    o.Name = '{table_name}'
            """)
            
            for row in cursor.fetchall():
                index_name = row[0]
                is_unique = bool(row[1])
                is_primary = bool(row[2])
                column_name = row[3]
                
                if index_name not in indexes:
                    indexes[index_name] = {
                        'columns': [],
                        'unique': is_unique,
                        'primary_key': is_primary,
                    }
                
                indexes[index_name]['columns'].append(column_name)
        
        except Exception:
            # Si no se puede acceder a MSysIndexes, retornar vacío
            pass
        
        return indexes
    
    def get_constraints(self, cursor, table_name):
        """Obtener restricciones de tabla"""
        constraints = {}
        
        # Obtener índices como restricciones
        indexes = self.get_indexes(cursor, table_name)
        for index_name, index_info in indexes.items():
            constraints[index_name] = {
                'columns': index_info['columns'],
                'primary_key': index_info['primary_key'],
                'unique': index_info['unique'],
                'foreign_key': None,
                'check': False,
                'index': True,
            }
        
        return constraints

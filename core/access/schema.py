from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.backends.utils import strip_quotes
from django.db.models import Index


class DatabaseSchemaEditor(BaseDatabaseSchemaEditor):
    """Editor de esquema para Access"""
    
    sql_create_table = "CREATE TABLE %(table)s (%(definition)s)"
    sql_rename_table = None  # Access no soporta RENAME TABLE
    sql_retablespace_table = None
    sql_delete_table = "DROP TABLE %(table)s"
    
    sql_create_column = "ALTER TABLE %(table)s ADD %(column)s %(definition)s"
    sql_alter_column = "ALTER TABLE %(table)s ALTER COLUMN %(column)s %(type)s"
    sql_alter_column_null = "ALTER TABLE %(table)s ALTER COLUMN %(column)s %(type)s NULL"
    sql_alter_column_not_null = "ALTER TABLE %(table)s ALTER COLUMN %(column)s %(type)s NOT NULL"
    sql_alter_column_default = "ALTER TABLE %(table)s ALTER COLUMN %(column)s SET DEFAULT %(default)s"
    sql_alter_column_no_default = "ALTER TABLE %(table)s ALTER COLUMN %(column)s DROP DEFAULT"
    sql_delete_column = "ALTER TABLE %(table)s DROP COLUMN %(column)s"
    sql_rename_column = None  # Access no soporta RENAME COLUMN
    
    sql_create_check = None  # Access no soporta CHECK constraints
    sql_delete_check = None
    
    sql_create_unique = "CREATE UNIQUE INDEX %(name)s ON %(table)s (%(columns)s)"
    sql_delete_unique = "DROP INDEX %(name)s ON %(table)s"
    
    sql_create_fk = "ALTER TABLE %(table)s ADD CONSTRAINT %(name)s FOREIGN KEY (%(column)s) REFERENCES %(to_table)s (%(to_column)s)"
    sql_delete_fk = "ALTER TABLE %(table)s DROP CONSTRAINT %(name)s"
    
    sql_create_index = "CREATE INDEX %(name)s ON %(table)s (%(columns)s)"
    sql_delete_index = "DROP INDEX %(name)s ON %(table)s"
    
    sql_create_pk = "ALTER TABLE %(table)s ADD CONSTRAINT %(name)s PRIMARY KEY (%(columns)s)"
    sql_delete_pk = "ALTER TABLE %(table)s DROP CONSTRAINT %(name)s"
    
    def __init__(self, connection, collect_sql=False, atomic=True):
        super().__init__(connection, collect_sql, atomic)
        self.deferred_sql = []
    
    def skip_default(self, field):
        """Omitir valor por defecto para ciertos campos"""
        return field.db_type(self.connection) in ('AUTOINCREMENT',)
    
    def _model_indexes_sql(self, model):
        """SQL para índices del modelo"""
        output = []
        for field in model._meta.local_fields:
            if field.db_index and not field.unique:
                output.append(self._create_index_sql(
                    model,
                    [field],
                    suffix="",
                    opclasses=(),
                    condition=None,
                ))
        return output
    
    def _create_index_sql(self, model, fields, *, name=None, suffix="", using="",
                         db_tablespace=None, col_suffixes=(), sql=None, opclasses=(),
                         condition=None):
        """Crear SQL para índice"""
        if name is None:
            name = self._create_index_name(model, fields, suffix)
        
        tablespace_sql = self._get_index_tablespace_sql(model, fields, db_tablespace)
        columns = [self.quote_name(f.column) for f in fields]
        
        return self.sql_create_index % {
            'name': self.quote_name(name),
            'table': self.quote_name(model._meta.db_table),
            'columns': ', '.join(columns),
            'extra': tablespace_sql,
        }
    
    def _delete_composed_index(self, model, fields, *args):
        """Eliminar índice compuesto"""
        index_name = self._create_index_name(model, fields)
        return self.sql_delete_index % {
            'name': self.quote_name(index_name),
            'table': self.quote_name(model._meta.db_table),
        }
    
    def _alter_field(self, model, old_field, new_field, old_type, new_type,
                    old_db_params, new_db_params, strict=False):
        """Alterar campo"""
        # Access tiene limitaciones en ALTER COLUMN
        if old_type != new_type:
            # Verificar si el cambio es compatible
            if not self._is_compatible_type_change(old_type, new_type):
                raise NotImplementedError(
                    f"Cannot alter field from {old_type} to {new_type} in Access"
                )
        
        super()._alter_field(model, old_field, new_field, old_type, new_type,
                           old_db_params, new_db_params, strict)
    
    def _is_compatible_type_change(self, old_type, new_type):
        """Verificar si el cambio de tipo es compatible"""
        # Mapeo de cambios compatibles en Access
        compatible_changes = {
            'TEXT': ['MEMO'],
            'INTEGER': ['LONG'],
            'DOUBLE': ['DECIMAL'],
        }
        
        return new_type in compatible_changes.get(old_type, [])
    
    def _rename_field_sql(self, table, old_field, new_field, new_type):
        """SQL para renombrar campo (no soportado en Access)"""
        # Access no soporta RENAME COLUMN directamente
        # Requiere crear nueva columna, copiar datos, eliminar antigua
        return []
    
    def _create_fk_sql(self, model, field, suffix):
        """Crear SQL para foreign key"""
        from_table = model._meta.db_table
        from_column = field.column
        to_table = field.target_field.model._meta.db_table
        to_column = field.target_field.column
        
        return self.sql_create_fk % {
            'name': self.quote_name(f"FK_{from_table}_{from_column}"),
            'table': self.quote_name(from_table),
            'column': self.quote_name(from_column),
            'to_table': self.quote_name(to_table),
            'to_column': self.quote_name(to_column),
        }
    
    def _delete_fk_sql(self, model, field, suffix):
        """Eliminar SQL para foreign key"""
        from_table = model._meta.db_table
        from_column = field.column
        
        return self.sql_delete_fk % {
            'name': self.quote_name(f"FK_{from_table}_{from_column}"),
            'table': self.quote_name(from_table),
        }
    
    def add_field(self, model, field):
        """Agregar campo a tabla"""
        definition, params = self.column_sql(model, field)
        
        if definition is None:
            return
        
        # Verificar si necesita valores por defecto
        if not field.null and not field.blank and field.default is not None:
            # Primero agregar la columna como nullable
            temp_definition = definition.replace('NOT NULL', 'NULL')
            sql = self.sql_create_column % {
                'table': self.quote_name(model._meta.db_table),
                'column': self.quote_name(field.column),
                'definition': temp_definition,
            }
            self.execute(sql, params)
            
            # Actualizar con valor por defecto
            default_sql = f"UPDATE {self.quote_name(model._meta.db_table)} SET {self.quote_name(field.column)} = ?"
            self.execute(default_sql, [field.default])
            
            # Cambiar a NOT NULL si es necesario
            if not field.null:
                alter_sql = self.sql_alter_column_not_null % {
                    'table': self.quote_name(model._meta.db_table),
                    'column': self.quote_name(field.column),
                    'type': field.db_type(self.connection),
                }
                self.execute(alter_sql)
        else:
            sql = self.sql_create_column % {
                'table': self.quote_name(model._meta.db_table),
                'column': self.quote_name(field.column),
                'definition': definition,
            }
            self.execute(sql, params)
        
        # Crear índice si es necesario
        if field.db_index and not field.unique:
            self.deferred_sql.append(self._create_index_sql(
                model, [field], suffix=""
            ))
    
    def remove_field(self, model, field):
        """Eliminar campo de tabla"""
        # Primero eliminar índices relacionados
        if field.db_index:
            index_name = self._create_index_name(model, [field])
            sql = self.sql_delete_index % {
                'name': self.quote_name(index_name),
                'table': self.quote_name(model._meta.db_table),
            }
            self.execute(sql)
        
        # Eliminar foreign key si existe
        if field.remote_field:
            fk_name = f"FK_{model._meta.db_table}_{field.column}"
            sql = self.sql_delete_fk % {
                'name': self.quote_name(fk_name),
                'table': self.quote_name(model._meta.db_table),
            }
            self.execute(sql)
        
        # Eliminar columna
        sql = self.sql_delete_column % {
            'table': self.quote_name(model._meta.db_table),
            'column': self.quote_name(field.column),
        }
        self.execute(sql)
    
    def alter_field(self, model, old_field, new_field, strict=False):
        """Alterar campo existente"""
        old_type = old_field.db_type(self.connection)
        new_type = new_field.db_type(self.connection)
        
        # Verificar si el cambio es posible
        if old_type != new_type:
            if not self._is_compatible_type_change(old_type, new_type):
                # Necesitamos recrear la columna
                self._recreate_column(model, old_field, new_field)
                return
        
        # Alterar tipo si es necesario
        if old_type != new_type:
            sql = self.sql_alter_column % {
                'table': self.quote_name(model._meta.db_table),
                'column': self.quote_name(old_field.column),
                'type': new_type,
            }
            self.execute(sql)
        
        # Alterar null/not null
        if old_field.null != new_field.null:
            if new_field.null:
                sql = self.sql_alter_column_null % {
                    'table': self.quote_name(model._meta.db_table),
                    'column': self.quote_name(old_field.column),
                    'type': new_type,
                }
            else:
                sql = self.sql_alter_column_not_null % {
                    'table': self.quote_name(model._meta.db_table),
                    'column': self.quote_name(old_field.column),
                    'type': new_type,
                }
            self.execute(sql)
    
    def _recreate_column(self, model, old_field, new_field):
        """Recrear columna (workaround para cambios incompatibles)"""
        # Esta es una operación compleja que requiere:
        # 1. Crear nueva columna temporal
        # 2. Copiar datos
        # 3. Eliminar columna antigua
        # 4. Renombrar columna temporal
        
        # Por simplicidad, lanzamos una excepción
        raise NotImplementedError(
            "Complex column alterations not supported in Access. "
            "Consider recreating the table."
        )


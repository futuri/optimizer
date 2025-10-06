from django.db.models.sql import compiler
from django.db import connection
import pyodbc as Database
import re

FORMAT_QMARK_REGEX = re.compile(r'(?<!%)%s')
TOP_NUM_REGEX = re.compile(r"\bTOP\s*\d+\b", re.IGNORECASE)

class SQLCompiler(compiler.SQLCompiler):
    """Compilador SQL para Access"""

    def as_sql(self, *args, **kwargs):
        """Compilar query a SQL"""
        sql, params = super().as_sql(*args, **kwargs)

        with_limits = kwargs.get('with_limits', True)
        if with_limits:
            limits = self.connection.ops.limit_offset_sql(
                self.query.low_mark, self.query.high_mark
            )
            sql_clean = TOP_NUM_REGEX.sub("", sql)
            if limits:
                sql = f"SELECT {limits} * FROM ({sql_clean}) AS subquery"

        sql = FORMAT_QMARK_REGEX.sub('?', sql)
        return sql, params

    def quote_name_unless_alias(self, name):
        """Entrecomillar nombre a menos que sea alias"""
        if name in self.query.alias_map:
            return name
        return self.connection.ops.quote_name(name)

class SQLInsertCompiler(compiler.SQLInsertCompiler):
    """Compilador SQL INSERT para Access"""

    def as_sql(self):
        """Compilar INSERT a SQL"""

        queries = []
        meta = self.query.get_meta()
        table = self.connection.ops.quote_name(meta.db_table)

        for obj in self.query.objs:
            original = self.query.fields or [meta.pk]
            self.query.fields = [
                f for f in original
                if getattr(obj, f.attname) is not None
            ]

            result = super(SQLInsertCompiler, self).as_sql()
            for sql, params in result:
                sql = FORMAT_QMARK_REGEX.sub('?', sql)
                queries.append((sql, params))

            self.query.fields = original


        return queries

class SQLDeleteCompiler(compiler.SQLDeleteCompiler):
    """Compilador SQL DELETE para Access"""

    def as_sql(self):
        """Compilar DELETE a SQL"""
        sql, params = super().as_sql()
        # Convertir %s a ? para Access
        sql = FORMAT_QMARK_REGEX.sub('?', sql)
        return sql, params


class SQLUpdateCompiler(compiler.SQLUpdateCompiler):
    """Compilador SQL UPDATE para Access"""

    def as_sql(self):
        """Compilar UPDATE a SQL"""
        print("Compilar UPDATE a SQL")
        sql, params = super().as_sql()
        print(f"SQL generado: {sql}")
        # Convertir %s a ? para Access
        sql = FORMAT_QMARK_REGEX.sub('?', sql)
        return sql, params


class SQLAggregateCompiler(compiler.SQLAggregateCompiler):
    """Compilador SQL de agregación para Access"""

    def as_sql(self):
        """Compilar agregación a SQL"""
        sql, params = super().as_sql()
        # Convertir %s a ? para Access
        sql = FORMAT_QMARK_REGEX.sub('?', sql)
        return sql, params
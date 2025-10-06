from django.db.backends.base.features import BaseDatabaseFeatures


class DatabaseFeatures(BaseDatabaseFeatures):
    """Características de la base de datos Access"""
    
    # Características soportadas
    supports_transactions = True
    supports_savepoints = False
    supports_tablespaces = False
    supports_timezones = False
    supports_microsecond_precision = False
    supports_regex_backreferencing = False
    supports_date_lookup_using_string = False
    supports_mixed_date_datetime_comparisons = False
    supports_select_intersection = False
    supports_select_difference = False
    supports_slicing_ordering_in_compound = False
    supports_parentheses_in_compound = False
    supports_over_clause = False
    supports_frame_range_fixed_distance = False
    supports_aggregate_filter_clause = False
    supports_order_by_nulls_modifier = False
    supports_logical_xor = False
    supports_select_union = True
    supports_select_for_update = False
    supports_select_for_update_nowait = False
    supports_select_for_update_skip_locked = False
    supports_select_for_update_of = False
    supports_update_conflicts = False
    supports_update_conflicts_with_target = False
    supports_ignore_conflicts = False
    supports_partial_indexes = False
    supports_functions_in_partial_indexes = False
    supports_expression_indexes = False
    supports_json_field = False
    supports_json_field_contains = False
    supports_primitives_in_json_field = False
    supports_json_object = False
    supports_column_check_constraints = False
    supports_table_check_constraints = False
    supports_paramstyle_pyformat = False
    supports_sequence_reset = False
    supports_temporal_subtraction = False
    supports_boolean_expr_in_select_clause = False
    supports_collation_on_charfield = False
    supports_collation_on_textfield = False
    supports_non_deterministic_collations = False
    supports_comparing_boolean_expr = False
    supports_cast_with_precision = False
    supports_unlimited_charfield = False
    
    # Características específicas de Access
    max_query_params = 768
    supports_subqueries_in_group_by = False
    supports_joins_on_pk = True
    uses_savepoints = False
    can_release_savepoints = False
    related_fields_match_type = False
    allow_sliced_subqueries_with_in = False
    has_select_for_update = False
    has_select_for_update_nowait = False
    has_bulk_insert = False
    uses_autocommit = True
    can_defer_constraint_checks = False
    has_check_constraints = False
    can_clone_databases = False
    supports_temporal_subtraction = False
    supports_bitwise_or = False
    supports_bitwise_and = False
    supports_bitwise_xor = False
    supports_bitwise_left_shift = False
    supports_bitwise_right_shift = False
    can_distinct_on_fields = False
    
    # Tipos de datos soportados
    supports_foreign_keys = True
    supports_check_constraints = False
    supports_column_check_constraints = False
    supports_table_check_constraints = False
    supports_unique_constraints = True
    supports_unspecified_pk = False
    supports_30_db_functions = False
    supports_explaining_query_execution = False
    supports_python_uuid = False
    django_test_skips = {
        'Access does not support this feature': {
            'admin_changelist.tests',
            'aggregation.tests',
            'annotations.tests',
            'basic.tests',
            'custom_pk.tests',
            'dates.tests',
            'datetimes.tests',
            'db_functions.tests',
            'delete.tests',
            'delete_regress.tests',
            'extra_regress.tests',
            'fixtures.tests',
            'fixtures_regress.tests',
            'foreign_object.tests',
            'generic_relations.tests',
            'get_or_create.tests',
            'indexes.tests',
            'inline_formsets.tests',
            'inspectdb.tests',
            'introspection.tests',
            'lookup.tests',
            'many_to_many.tests',
            'many_to_one.tests',
            'many_to_one_null.tests',
            'migrations.tests',
            'model_fields.tests',
            'model_formsets.tests',
            'model_inheritance.tests',
            'model_inheritance_regress.tests',
            'model_regress.tests',
            'multiple_database.tests',
            'mutually_referential.tests',
            'null_fk.tests',
            'null_queries.tests',
            'one_to_one.tests',
            'or_lookups.tests',
            'order_with_respect_to.tests',
            'ordering.tests',
            'pagination.tests',
            'proxy_models.tests',
            'queries.tests',
            'queryset_pickle.tests',
            'raw_query.tests',
            'reserved_names.tests',
            'reverse_lookup.tests',
            'save_delete_hooks.tests',
            'select_related.tests',
            'select_related_onetoone.tests',
            'select_related_regress.tests',
            'serializers.tests',
            'signals.tests',
            'string_lookup.tests',
            'tablespaces.tests',
            'test_utils.tests',
            'timezones.tests',
            'transactions.tests',
            'unmanaged_models.tests',
            'update.tests',
            'utils_tests.tests',
            'validation.tests',
        },
    }

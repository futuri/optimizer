from django.contrib import admin
from optimization.models.optimization import Optimization as OptimizationModel
from optimization.models.config import Config as ConfigModel


@admin.register(OptimizationModel)
class OptimizationAdmin(admin.ModelAdmin):
    pass


@admin.register(ConfigModel)
class ConfigModelAdmin(admin.ModelAdmin):
    list_display = ("enabled","name","default","drill_diameter","saw_width", "small_dimension_threshold", "perimeter_threshold", "max_grouping_length", "updated_at")
    fields = ("enabled","name","default","drill_diameter","saw_width", "small_dimension_threshold", "perimeter_threshold", "max_grouping_length", "created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")
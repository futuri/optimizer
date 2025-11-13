from django.contrib import admin
from optimization.models.optimization import Optimization as OptimizationModel
from optimization.models.config import Config as ConfigModel


@admin.register(OptimizationModel)
class OptimizationAdmin(admin.ModelAdmin):
    pass


@admin.register(ConfigModel)
class ConfigModelAdmin(admin.ModelAdmin):
    list_display = ("name","default","saw_width", "small_dimension_threshold", "perimeter_threshold", "updated_at")
    fields = ("name","default","saw_width", "small_dimension_threshold", "perimeter_threshold", "created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")
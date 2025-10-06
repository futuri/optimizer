from django.contrib import admin
from optimization.models.optimization import Optimization as OptimizationModel

@admin.register(OptimizationModel)
class OptimizationAdmin(admin.ModelAdmin):
    pass
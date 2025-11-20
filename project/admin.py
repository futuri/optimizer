from django.contrib import admin

from project.models.project import Project as ProjectModel
from project.models.panel import Panel as PanelModel

admin.site.register(ProjectModel)

@admin.register(PanelModel)
class PanelAdmin(admin.ModelAdmin):
    list_display = ['id', 'project',  'depth','width', 'cuts', 'params']

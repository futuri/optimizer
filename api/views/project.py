from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.shortcuts import redirect
from optimization.models.optimization import Optimization as OptimizationModel
from django.conf import settings
from django.http import Http404
from django.views.static import serve
import os
from haixun.utils.edges import EdgesUtil
from project.models.panel import Panel as PanelModel, PanelSerializer
from project.models.project import Project as ProjectModel

@method_decorator(csrf_exempt, name="dispatch")
class ProjectView(View):
    def get(self, request, id):
        project = ProjectModel.objects.filter(id=id).first()
        if not project:
            return JsonResponse({"error": "Proyecto no encontrado"}, status=200)

        # Obtener paneles relacionados
        panels = project.panels.all()
        panels_data = PanelSerializer(panels, many=True).data

        # Retornar el proyecto y sus paneles
        return JsonResponse(
            {
                "id": project.id,
                "name": project.name,
                "boards": project.boards,
                "edges": project.edges,
                "panels": panels_data,
            },
            status=200,
        )


class ProjectsView(View):
    def get(self, request):
        queryset = OptimizationModel.objects.all().order_by("-created_at")[:20]
        projects = []
        for optimization in queryset:
            projects.append(
                {
                    "project": optimization.project,
                    "id": optimization.id,
                    "name": optimization.name,
                    "started_at": (
                        optimization.started_at.isoformat()
                        if optimization.started_at
                        else None
                    ),
                    "status": optimization.status,
                    "success": optimization.success,
                    "files": (
                        optimization.files if optimization.files is not None else []
                    ),
                    "order": optimization.order,
                }
            )
        return JsonResponse(projects, safe=False)
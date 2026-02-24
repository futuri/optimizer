from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from haixun.services.xml.generator import XMLGenerator
from haixun.tasks.baropt import BarOpt as BarOptTask
from optimization.models.optimization import Optimization as OptimizationModel
from api.utils import json_to_lines, edgebanding, group_small_boards_data
import json
from django.conf import settings
import os
from django.utils.text import slugify
from optimization.models.config import Config as ConfigModel
import uuid
from project.models.panel import Panel as PanelModel
from project.models.project import Project as ProjectModel
from project.utils.panel import PanelsUtil, OrderUtil, delete_panel_key
import traceback


@method_decorator(csrf_exempt, name="dispatch")
class OptimizeView(View):

    def get(self, request):
        # PARAMETRO
        project_id = request.GET.get("id")

        return JsonResponse({"message": "Optimización en proceso"}, status=202)

    MELAMINA_BLANCO_18MM = 'blanco18'
    TABLEROS_ID = 26
    TAPACANTOS_ID = 2

    def post(self, request):
        try:
            id = request.POST.get("id", None)
            action = request.POST.get("action", "save")
            name = request.POST.get("name", "")

            board_ids = request.POST.getlist("boards")
            edge_ids = request.POST.getlist("edges")

            if id is not None:
                projectModel = ProjectModel.objects.filter(id=id).first()
                projectModel.name = name
                projectModel.boards = board_ids
                projectModel.edges = edge_ids
                projectModel.save(update_fields=["name", "boards", "edges"])
                projectModel.panels.all().delete()
            else:
                projectModel = ProjectModel.objects.create(
                    name=name,
                    boards=board_ids,
                    edges=edge_ids,
                )

            panel_instances = []

            # Procesar paneles con fallback de material
            # Usar el ID del proyecto creado o el ID existente
            project_id = projectModel.id
            panels = PanelsUtil(request.POST, project_id, self.MELAMINA_BLANCO_18MM)

            for panel in panels:

                panel_instances.append(
                    PanelModel(
                        key=panel.get("key"),
                        project=projectModel,
                        material=panel.get("material"),
                        quantity=panel.get("quantity"),
                        depth=panel.get("depth"),
                        width=panel.get("width"),
                        borders=panel.get("borders"),
                        edges=panel.get("edges"),
                        texture=panel.get("texture"),
                        cuts=panel.get("cuts"),
                        params=panel.get("params"),
                        description=panel.get("description"),
                    )
                )

            panel_instances = list(reversed(panel_instances))
            if panel_instances:
                PanelModel.objects.bulk_create(panel_instances)
                # Invalidar el caché de claves de paneles después de guardar
                delete_panel_key(projectModel.id)

            data = OrderUtil(
                panels=panels,
                project={"id": projectModel.id, "name": projectModel.name},
                customer_id=1,
            )
        except Exception as e:
            trace = traceback.format_exc()
            return JsonResponse(
                {"status": "error", "message": str(e), "trace": trace}, status=200
            )

        ########################
        # INICIO OPTIMIZACION
        ########################

        try:
            enabled = False
            saw_width = 4  # ancho de corte de la sierra
            small_dimension_threshold = 100  # umbral para considerar dimensión pequeña
            perimeter_threshold = 600  # umbral de perímetro para agrupar
            max_grouping_length = 450  # longitud máxima para agrupar piezas pequeñas

            # consulto el default config para obtener los 3 parametros
            try:
                config = ConfigModel.objects.get(default=True)
                enabled = config.enabled
                saw_width = config.saw_width
                small_dimension_threshold = config.small_dimension_threshold
                perimeter_threshold = config.perimeter_threshold
                max_grouping_length = config.max_grouping_length
            except ConfigModel.DoesNotExist:
                pass

            if enabled:
                # Agrupar piezas pequeñas antes de convertir a líneas
                data = group_small_boards_data(
                    data,
                    saw_width,
                    small_dimension_threshold,
                    perimeter_threshold,
                    max_grouping_length,
                )

            lines = json_to_lines(data)
            # bandings = edgebanding(data)
            project = data.get("project", None)
            customer = data.get("customer", None)

            project_id = project.get("id", "unknown")
            attrs = {
                "orderID": str(project_id),
                "orderName": str(project.get("name", ""))[:40],
                "productNumber": "",
                "dealerName": "SAVEC",
                "customerName": customer,
            }

            optimizationModel = OptimizationModel.objects.create(
                project=project_id,
                name=project.get("name", "")[:1000],
                customer=customer,
                params=data,
            )

            projectModel.optimization = optimizationModel.id
            projectModel.save(update_fields=["optimization"])

            optimizationModel.mark_preparing()

            xml = XMLGenerator.build(attrs, lines, config)

            directory = os.path.join(
                settings.BASE_DIR, "static", "optimization", str(optimizationModel.id)
            )
            os.makedirs(directory, exist_ok=True)

            file = os.path.join(directory, f"{project_id}.xml")
            with open(file, "wb") as f:
                f.write(xml)

            # if optimization.files is None:
            optimizationModel.files = []
            optimizationModel.files.append(file)
            optimizationModel.save()

            if action == "optimize":
                BarOptTask.optimize.delay(
                    optimization_id=optimizationModel.id, project_id=str(project_id)
                )
                return JsonResponse(
                    {
                        "status": "success",
                        "project": project_id,
                        "optimization": optimizationModel.id,
                    },
                    status=202,
                )

            if action == "xml":
                return JsonResponse(
                    {
                        "status": "success",
                        "project": project_id,
                        "optimization": optimizationModel.id,
                        "file": file,
                    },
                    status=202,
                )

            return JsonResponse(
                {"status": "success", "project": project_id}, status=202
            )

        except Exception as e:
            trace = traceback.format_exc()
            return JsonResponse(
                {"status": "error", "message": str(e), "trace": trace}, status=200
            )

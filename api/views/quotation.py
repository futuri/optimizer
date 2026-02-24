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
from project.tasks.conformity import ConformityTask
from haixun.utils.bdferreteria import BDFerreteriaUtil
from baropt.models.batch import Batch as BaroptBatchModel, Optsolution as BaroptOptsolutionModel, Inputpminfo as BaroptInputpminfoModel, Outrecs as BaroptOutrecsModel, Pmproduceinfo as BaroptPmproduceinfoModel

@method_decorator(csrf_exempt, name="dispatch")
class QuotationView(View):
    def get(self, request):
        # PARAMETRO
        project_id = request.GET.get("id")

        return JsonResponse({"message": "Cotizacion en proceso"}, status=202)

    def post(self, request):
        raw = json.loads(request.body)
        #print(json.dumps(raw, indent=2))
        #return JsonResponse({}, status=200)
        
        project_id = raw.get("order_info", {}).get("orderid")
        if project_id is None:
            return JsonResponse({"status": "error", "message": "ID de proyecto no proporcionado"}, status=400)

        project = ProjectModel.objects.filter(id=project_id).first()
        if project is None:
            return JsonResponse({"status": "error", "message": "Proyecto no encontrado"}, status=404)
        
        optimization = OptimizationModel.objects.filter(id=project.optimization).first()
        if optimization is None:
            return JsonResponse({"status": "error", "message": "Optimización no encontrada"}, status=404)

        try:
            #print(json.dumps(data, indent=2))

            optimization.mark_preparing()

            pedido = BDFerreteriaUtil.pedido(project_id=project_id, optimization=optimization, raw=raw)
            if pedido.get("status") == "success":
                optimization.mark_finished(order=pedido.get("id"))
                ConformityTask.generate.apply_async(
                    args=(optimization.id, project_id),
                    task_id=f"conformity_{optimization.id}_{project_id}",
                    #countdown=86400,
                )
            else:
                optimization.mark_failed(notes=pedido.get("message"))
                return JsonResponse({"status": "error", "message": pedido.get("message", "Error desconocido")}, status=202)

            return JsonResponse(
                {
                    "status": "success",
                    "project": project.id,
                    "optimization": optimization.id,
                    "batch_id": None,
                },
                status=202,
            )

        except Exception as e:
            trace = traceback.format_exc()
            return JsonResponse(
                {"status": "error", "message": str(e), "trace": trace}, status=200
            )

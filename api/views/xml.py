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



@method_decorator(csrf_exempt, name='dispatch')
class XMLView(View):

    def post(self, request):
        try:
            enabled = False
            saw_width = 4  # ancho de corte de la sierra
            small_dimension_threshold = 100  # umbral para considerar dimensión pequeña
            perimeter_threshold = 600  # umbral de perímetro para agrupar
            max_grouping_length = 450  # longitud máxima para agrupar piezas pequeñas

            #json data on body utf-8
            data = json.loads(request.body.decode('utf-8'))

            #consulto el default config para obtener los 3 parametros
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
                data = group_small_boards_data(data, saw_width, small_dimension_threshold, perimeter_threshold, max_grouping_length)
            
            lines = json_to_lines(data)
            #bandings = edgebanding(data)
            project = data.get("project", None)
            customer = data.get("customer", None)

            project_id = project.get("id", "unknown")
            attrs = {
                'orderID': str(project_id),
                'orderName': str(project.get("name", ""))[:40],
                'productNumber': "",
                'dealerName': 'SAVEC',
                'customerName': customer
            }

            xml = XMLGenerator.build(attrs, lines)

            directory = os.path.join(settings.BASE_DIR, "static", "projects", str(project_id))
            os.makedirs(directory, exist_ok=True)

            path = os.path.join(directory, f"{project_id}.xml")
            with open(path, "wb") as f:
                f.write(xml)

            return JsonResponse({"status": "success", "project": project_id}, status=200)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=200)
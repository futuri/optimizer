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
class OptimizeView(View):


    def get(self, request):
        #PARAMETRO
        project_id = request.GET.get('id')

        return JsonResponse({"message": "Optimización en proceso"}, status=202)

    def post(self, request):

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
        bandings = edgebanding(data)
        project = data.get("project", None)
        customer = data.get("customer", None)

        project_id = project.get("id", "unknown")
        attrs = {
            'orderID': str(project_id),
            'orderName': str(project.get("name", ""))[:35],
            'productNumber': "",#str(project_id)[:5]
            'dealerName': 'SAVEC',
            'customerName': customer
        }

        optimization = OptimizationModel.objects.create(
            project=project_id,
            name=project.get("name", "")[:1000],
            customer=customer,
            params=data
        )
        optimization.mark_preparing()

        xml = XMLGenerator.build(attrs, lines)

        directory = os.path.join(settings.BASE_DIR, "static", "projects", str(project_id))
        os.makedirs(directory, exist_ok=True)

        path = os.path.join(directory, f"{project_id}.xml")
        with open(path, "wb") as f:
            f.write(xml)

        #if optimization.files is None:
        optimization.files = []
        optimization.files.append(path)
        optimization.save()
        BarOptTask.optimize.delay(optimization_id=optimization.id, project_id=str(project_id))

        return JsonResponse({"message": "Optimización en proceso"}, status=202)

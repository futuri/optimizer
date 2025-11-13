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

    SAW_WIDTH = 4  # Ancho de corte de la sierra
    SMALL_DIMENSION_THRESHOLD = 100  # Umbral para considerar dimensión pequeña
    PERIMETER_THRESHOLD = 600  # Umbral de perímetro para agrupar


    def get(self, request):
        #PARAMETRO
        project_id = request.GET.get('id')

        return JsonResponse({"message": "Optimización en proceso"}, status=202)

    def post(self, request):
        #json data on body utf-8
        data = json.loads(request.body.decode('utf-8'))

        #consulto el default config para obtener los 3 parametros
        try:
            config = ConfigModel.objects.get(default=True)
            self.SAW_WIDTH = config.saw_width
            self.SMALL_DIMENSION_THRESHOLD = config.small_dimension_threshold
            self.PERIMETER_THRESHOLD = config.perimeter_threshold
        except ConfigModel.DoesNotExist:
            pass
        # Agrupar piezas pequeñas antes de convertir a líneas
        data = group_small_boards_data(data, self.SAW_WIDTH, self.SMALL_DIMENSION_THRESHOLD, self.PERIMETER_THRESHOLD)

        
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

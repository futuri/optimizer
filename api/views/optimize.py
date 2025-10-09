from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from haixun.services.xml.generator import XMLGenerator
from haixun.tasks.baropt import BarOpt as BarOptTask
from optimization.models.optimization import Optimization as OptimizationModel
from api.utils import json_to_lines, edgebanding
import json
from django.conf import settings
import os
from django.utils.text import slugify


@method_decorator(csrf_exempt, name='dispatch')
class OptimizeView(View):
    def get(self, request):
        #PARAMETRO
        project_id = request.GET.get('id')

        return JsonResponse({"message": "Optimización en proceso"}, status=202)

    def post(self, request):
        #json data on body utf-8
        data = json.loads(request.body.decode('utf-8'))
        lines = json_to_lines(data)
        bandings = edgebanding(data)
        print("----------------")
        print(bandings)
        print("----------------")
        project = data.get("project", None)

        print("<<<<<<<<<<<")
        print(project)
        print(">>>>>>>>>>")
        customer = data.get("customer", None)


        project_id = project.get("id", "unknown")
        attrs = {
            'orderID': str(project_id),
            'orderName': slugify(project.get("name", ""))[:5],
            'productNumber': str(project_id)[:5],
            'dealerName': 'SAVEC',
            'customerName': customer,
            'plate_Remarks': project.get("name", "")[:10],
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

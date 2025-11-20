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
            return JsonResponse({"status": "success", "project": '0'}, status=200)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=200)
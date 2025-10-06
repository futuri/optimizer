from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import redirect
from django.http import HttpResponse

import subprocess
import requests
import os
import re

@method_decorator(csrf_exempt, name='dispatch')
class DiagramView(View):

    @xframe_options_exempt
    def get(self, request, id):
        return HttpResponse("No se pudo descargar el archivo, intenta nuevamente actualizando la página", status=200)

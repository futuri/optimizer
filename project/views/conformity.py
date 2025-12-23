from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import HttpResponse, JsonResponse, FileResponse
from django.urls import reverse
from django.db.models import Q
from django.utils.html import escape
from sale.models.bdferreteria import Producto as ProductoModel, ProductoSerializer
from project.models.panel import Panel as PanelModel
from project.models.project import Project as ProjectModel
from optimization.models.optimization import Optimization as OptimizationModel
from project.utils.svg import build_panel_svg, build_panel_svg_group, build_board_svg_group
from project.utils.panel import cache_set, cache_get, cache_delete
from project.utils.board import BoardUtil
from project.tasks.conformity import ConformityTask
from celery.result import AsyncResult
import requests
import os
import uuid
import json
import re
import hashlib
import subprocess
import tempfile
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from baropt.models.batch import Batch as BatchModel, Outrecs as OutrecsModel, Optsolution as OptsolutionModel, Inputpminfo as InputpminfoModel, Pmproduceinfo as PmproduceinfoModel
from baropt.models.batch import BatchSerializer, OutrecsSerializer, OptsolutionSerializer, InputpminfoSerializer, PmproduceinfoSerializer

PANEL_BORDER_GAP_MIN = 1
PANEL_BORDER_GAP_RATIO = 35
PANEL_EDGE_GAP_MIN = 1
PANEL_EDGE_GAP_RATIO = 20

PANEL_SVG_WIDTH = 80
PANEL_SVG_HEIGHT = 80

PANEL_OUTLINE_STROKE_WIDTH = 2
PANEL_BORDER_STROKE_WIDTH = 2
PANEL_EDGE_STROKE_WIDTH = 2

PANEL_LABEL_FONT_SIZE = 75

# Configuración de paginación PDF
ROWS_PER_PAGE = 7


class ConformityPDFView(View):

    def get(self, request, optimization_id, project_id):

        optimization = OptimizationModel.objects.filter(pk=optimization_id).first()
        if not optimization:
            return HttpResponse("Optimización no encontrada", status=404)
        
        project = ProjectModel.objects.filter(pk=project_id).first()
        if not project:
            return HttpResponse("Proyecto no encontrado", status=404)

        task_id = f"conformity_{optimization_id}_{project_id}"
        task_result = AsyncResult(task_id)
        
        pdf_dir = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), 'static', 'optimization', str(optimization_id))
        pdf_path = os.path.join(pdf_dir, f"{project_id}.pdf")

        if os.path.exists(pdf_path):
            return redirect(f'/static/optimization/{optimization_id}/{project_id}.pdf', permanent=True)
        elif task_result.state not in ['PENDING', 'STARTED']:
            ConformityTask.generate.apply_async(
                args=(optimization_id, project_id),
                task_id=task_id
            )

        return render(request, 'pages/templates/conformity.html', {
            'optimization_id': optimization_id,
            'project_id': project_id,
        })
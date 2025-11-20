from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.db.models import Q
from project.models.bdferreteria import Producto as ProductoModel, ProductoSerializer
from project.utils import PanelsUtil, OrderUtil, delete_panel_key
from project.models.panel import Panel as PanelModel
from project.models.project import Project as ProjectModel
import requests
import os
import uuid
import json

class ProjectView(View):

    MELAMINA_BLANCO_18MM = 591
    TABLEROS_ID = 26
    TAPACANTOS_ID = 2

    def get(self, request, id=None):

        if 'optimize' in request.GET and id is not None:
            return render(request, 'page/templates/optimize.html', {'project_id': id})

        tableros = (
            ProductoModel.objects.using('ferretero')
            .filter(idcategoria=self.TABLEROS_ID, web=True)
            .exclude(
                Q(descripcion__icontains='INSTALACION') |
                Q(descripcion__icontains='INSTALACIÓN')
            )
            .all()
        )
        tapacantos = (
            ProductoModel.objects.using('ferretero')
            .filter(idsubcategoria=self.TAPACANTOS_ID, web=True)
            .exclude(
                Q(descripcion__icontains='INSTALACION') |
                Q(descripcion__icontains='INSTALACIÓN')
            )
            .all()
        )

        tableros_serialized = ProductoSerializer(tableros, many=True).data
        tapacantos_serialized = ProductoSerializer(tapacantos, many=True).data

        project_data = {}
        panels_payload = []
        selected_board_ids = []
        selected_edge_ids = []

        if id is not None:

            project_instance = get_object_or_404(
                ProjectModel.objects.prefetch_related('panels'),
                pk=id
            )

            project_data = {
                "id": project_instance.id,
                "name": project_instance.name or "",
                "status": project_instance.status,
            }

            if isinstance(project_instance.boards, (list, tuple)):
                selected_board_ids = [str(value) for value in project_instance.boards if value is not None]
            if isinstance(project_instance.edges, (list, tuple)):
                selected_edge_ids = [str(value) for value in project_instance.edges if value is not None]

            panels = list(project_instance.panels.all().order_by('id'))

            material_ids = []
            for panel in panels:
                if panel.material:
                    try:
                        material_ids.append(int(panel.material))
                    except (TypeError, ValueError):
                        continue

            material_map = {}
            if material_ids:
                productos = ProductoModel.objects.using('ferretero').filter(id__in=material_ids)
                material_map = {producto.id: producto for producto in productos}

            for panel in panels:
                material_id = None
                material_info = None

                if panel.material:
                    try:
                        material_id = int(panel.material)
                    except (TypeError, ValueError):
                        material_id = None

                if material_id is not None:
                    producto = material_map.get(material_id)
                    if producto:
                        material_info = {
                            "id": producto.id,
                            "name": producto.descripcion or "",
                            "height": producto.espesor or 0,
                            "depth": producto.largo or 0,
                            "width": producto.ancho or 0,
                            "rotate": producto.rotacion or 0,
                        }

                panels_payload.append({
                    "id": panel.id,
                    "material_id": str(material_id) if material_id is not None else "",
                    "material_data": material_info,
                    "quantity": panel.quantity or 1,
                    "depth": panel.depth if panel.depth is not None else "",
                    "width": panel.width if panel.width is not None else "",
                    "borders": panel.borders,
                    "edges": panel.edges,
                    "texture": panel.texture,
                    "allow_rotation": panel.texture is False or panel.texture is None,
                    "cuts": panel.cuts or "",
                    "params": panel.params,
                    "description": panel.description or "",
                    "border_code": self._build_border_code(panel.borders),
                })

        context = {
            'tableros': tableros_serialized,
            'tapacantos': tapacantos_serialized,
            'project': project_data,
            'project_panels': panels_payload,
            'selected_board_ids': selected_board_ids,
            'selected_edge_ids': selected_edge_ids,
            'editable': True
        }
        return render(request, 'page/templates/project.html', context)

    def post(self, request, id=None):
        action = request.POST.get('action', 'save')
        name = request.POST.get('name') or f"Proyecto {uuid.uuid4().hex[:8]}"

        board_ids = request.POST.getlist('boards')
        edge_ids = request.POST.getlist('edges')

        if id is not None:
            project = get_object_or_404(ProjectModel, pk=id)
            project.name = name
            project.boards = board_ids
            project.edges = edge_ids
            project.save(update_fields=['name', 'boards', 'edges'])
            project.panels.all().delete()
        else:
            project = ProjectModel.objects.create(
                name=name,
                boards=board_ids,
                edges=edge_ids,
            )

        panel_instances = []

        # Procesar paneles con fallback de material
        # Usar el ID del proyecto creado o el ID existente
        project_id = project.id
        panels = PanelsUtil(request.POST, project_id, self.MELAMINA_BLANCO_18MM)

        for panel in panels:

            panel_instances.append(PanelModel(
                key=panel.get('key'),
                project=project,
                material=panel.get('material'),
                quantity=panel.get('quantity'),
                depth=panel.get('depth'),
                width=panel.get('width'),
                borders=panel.get('borders'),
                edges=panel.get('edges'),
                texture=panel.get('texture'),
                cuts=panel.get('cuts'),
                params=panel.get('params'),
                description=panel.get('description')
            ))

        if panel_instances:
            PanelModel.objects.bulk_create(panel_instances)
            # Invalidar el caché de claves de paneles después de guardar
            delete_panel_key(project.id)


        if action == 'optimize':
            optimizer = OrderUtil(panels=panels, project={"id": project.id, "name": project.name}, customer_id=1)

            try:
                response = requests.post(f"{os.getenv('HTTP_OPTIMIZER_URL')}/api/optimize/", json=optimizer)
                response.raise_for_status()
                return redirect(f"{reverse('project', args=[project.id])}?optimize")
                #return JsonResponse({'status': 'optimization started'}, status=200)
            except requests.RequestException:
                return JsonResponse({'error': 'Optimization service unavailable'}, status=200)
        if action == 'xml':
            optimizer = OrderUtil(panels=panels, project={"id": project.id, "name": project.name}, customer_id=1)
            response = requests.post(f"{os.getenv('HTTP_OPTIMIZER_URL')}/api/xml/", json=optimizer)

            try:
                data = response.json()
                if data.get('status') == 'success':
                    xml_project_id = data.get('project')
                    return redirect(f"{os.getenv('HTTP_OPTIMIZER_URL')}/static/projects/{xml_project_id}/{xml_project_id}.xml")
            except (requests.RequestException, ValueError):
                pass

        return redirect(reverse('project', args=[project.id]))

    @staticmethod
    def _build_border_code(borders):
        if not borders:
            return ""

        if isinstance(borders, str):
            try:
                borders = json.loads(borders)
            except (json.JSONDecodeError, TypeError, ValueError):
                return ""

        code = []
        for position in ['0', '1', '2', '3']:
            border = borders.get(position) if isinstance(borders, dict) else None
            thickness = border.get('thickness') if isinstance(border, dict) else None
            code.append(str(thickness) if thickness not in (None, '') else '0')

        return ''.join(code)
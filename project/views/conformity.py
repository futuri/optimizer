from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.db.models import Q
from django.utils.html import escape
from sale.models.bdferreteria import Producto as ProductoModel, ProductoSerializer
from project.models.panel import Panel as PanelModel
from project.models.project import Project as ProjectModel
from optimization.models.optimization import Optimization as OptimizationModel
from project.svg_utils import build_panel_svg, build_panel_svg_group, build_board_svg_group
from project.utils import cache_set, cache_get, cache_delete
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
ROWS_PER_PAGE = 10


def fetch_optimizer_boards(project_id):
    """Obtiene tableros del API optimizer y agrupa outrecs por tablero"""
    try:
        url = f"https://optimizer.savec.pe/api/baropt/{project_id}/"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        outrecs = data.get("outrecs", [])

        # Validar tamaño del array
        if len(outrecs) > 400:
            return {}

        boards_by_paiyno = defaultdict(list)

        for outrec in outrecs:
            paiyno = int(outrec.get("paiyno", 0))
            boards_by_paiyno[paiyno].append(outrec)

        return dict(sorted(boards_by_paiyno.items()))
    except Exception as e:
        return {}


def get_board_product_info(color_id, clave=False):
    """Obtiene información del tablero desde caché o ProductoModel usando color como id o clave"""
    cache_key = f"get_board_product_info:{color_id}:clave={clave}"

    cached_product = cache_get(cache_key)

    try:
        if cached_product is not None:
            product = cached_product
        else:
            if clave:
                product = ProductoModel.objects.using("ferretero").filter(clave=str(color_id)).first()
            else:
                product = ProductoModel.objects.using("ferretero").filter(id=str(color_id)).first()

        if product:
            # Guardar el objeto del modelo directamente en caché
            cache_set(cache_key, product)
            return {
                "id": product.clave,
                "descripcion": product.descripcion,
                "largo": product.largo or 2440,
                "ancho": product.ancho or 2150,
                "espesor": product.espesor or 18,
            }
        return {"largo": 2440, "ancho": 2150, "espesor": 18}
    except Exception:
        return {"largo": 2440, "ancho": 2150, "espesor": 18}


def get_grouped_panels(project,clave=False):
    """Obtiene paneles agrupados por características - función reutilizable"""
    panels = PanelModel.objects.filter(project=project)

    material_ids = {str(panel.material) for panel in panels if panel.material}
    material_map = {}

    if material_ids:
        # Crear hash con clave única para este conjunto de materiales
        materials_hash = hash(frozenset(material_ids))
        cache_key = f"materials_batch:{materials_hash}"

        # Intentar obtener todo el batch del caché
        cached_materials = cache_get(cache_key)

        if cached_materials is None:
            # Si no está en caché, consultar BD
            if clave:
                materials = ProductoModel.objects.using("ferretero").filter(clave__in=material_ids)
                material_map = {str(material.clave): material for material in materials}
            else:
                materials = ProductoModel.objects.using("ferretero").filter(id__in=material_ids)
                material_map = {str(material.id): material for material in materials}

            # Almacenar todo el batch en caché
            cache_set(cache_key, material_map)
        else:
            material_map = cached_materials

    grouped_panels = {}
    for panel in panels:
        key_string = json.dumps(
            {
                "material": panel.material,
                "depth": panel.depth,
                "width": panel.width,
                "borders": panel.borders if panel.borders else None,
                "edges": panel.edges if panel.edges else None,
                "cuts": panel.cuts if panel.cuts else None,
                "description": panel.description,
            },
            sort_keys=True,
            default=str,
        )
        key = str(uuid.uuid5(uuid.NAMESPACE_DNS, key_string))
        material_obj = material_map.get(str(panel.material))

        if key not in grouped_panels:
            grouped_panels[key] = {
                "uuid": key,
                "material": material_obj,
                "depth": panel.depth,
                "width": panel.width,
                "borders": panel.borders,
                "edges": panel.edges,
                "cuts": panel.cuts,
                "description": panel.description,
                "quantity": 0,
                "panels": [],
                "accepted": False,
            }
        grouped_panels[key]["quantity"] += panel.quantity
        grouped_panels[key]["panels"].append(panel)

    return grouped_panels, material_map


def extract_panel_key_letter(name):
    """Extrae la letra del identificador final (ej: 'Prueba #A' -> 'A')"""
    if not name:
        return None
    match = re.search(r'#([A-Za-z]+)$', str(name))
    return match.group(1) if match else None


def get_panel_pieces_by_board(outrecs, project_id):
    """Obtiene lista de piezas únicas de un tablero con sus dibujos"""
    pieces_map = {}

    for outrec in outrecs:
        name = outrec.get("name", "")
        panel_key = extract_panel_key_letter(name)

        if not panel_key:
            continue

        if panel_key not in pieces_map:
            cache_key = f"panel:{project_id}:{panel_key}"
            panel = cache_get(cache_key)

            if panel is None:
                panel = PanelModel.objects.filter(key=panel_key, project_id=project_id).first()
                if panel:
                    cache_set(cache_key, panel)

            cuts = None
            if panel and panel.cuts:
                cuts = str(panel.cuts).strip()

            pieces_map[panel_key] = {
                "code": panel_key,
                "width": outrec.get("width"),
                "height": outrec.get("height"),
                "description": panel.description if panel else "",
                "cuts": cuts,
                "quantity": 0,
            }

        pieces_map[panel_key]["quantity"] += 1

    return list(pieces_map.values())


class OldConformityPDFView(View):

    def get(self, request, id):
        project = ProjectModel.objects.filter(pk=id).first()
        if not project:
            return HttpResponse("Proyecto no encontrado", status=404)

        # Obtener tableros del API optimizer
        boards_by_paiyno = {}#fetch_optimizer_boards(id)

        # Preparar tableros con información de productos
        boards_list = []
        for board_idx, (paiyno, outrecs) in enumerate(boards_by_paiyno.items()):
            if outrecs:
                color_id = outrecs[0].get("color")
                board_info = get_board_product_info(color_id)
                pieces = get_panel_pieces_by_board(outrecs, id)
                board_data = {
                    "paiyno": paiyno,
                    "board_width": board_info.get("largo", 2440),
                    "board_height": board_info.get("ancho", 2150),
                    "board_info": board_info,
                    "outrecs": outrecs,
                    "pieces": pieces,
                    "drawing_group": build_board_svg_group({
                        "board_width": board_info.get("largo", 2440),
                        "board_height": board_info.get("ancho", 2150),
                        "board_info": board_info,
                        "outrecs": outrecs,
                    }, board_idx, id),
                }
                boards_list.append(board_data)

        # Obtener paneles agrupados del proyecto
        grouped_panels, material_map = get_grouped_panels(project)

        # Preparar lista de paneles con dibujos
        panels_list = []
        for key, group in grouped_panels.items():
            group["drawing_group"] = build_panel_svg_group(group, x=0, y=0)
            panels_list.append(group)

        panels_list.reverse()

        # Obtener leyenda de cantos
        edges_legend = []
        board_edges_legend = []
        boards_legend = []
        edge_ids_set = set()
        panel_edge_ids_set = set()

        if project.edges:
            for edge_id in project.edges:
                if edge_id:
                    edge_ids_set.add(str(edge_id))

        panels = PanelModel.objects.filter(project=project)
        material_ids_set = set()
        for panel in panels:
            if panel.material:
                material_ids_set.add(str(panel.material))

        if material_ids_set:
            # Crear hash para este batch de materiales
            boards_hash = hash(frozenset(material_ids_set))
            boards_cache_key = f"boards_query:{boards_hash}"

            cached_boards = cache_get(boards_cache_key)
            if cached_boards is None:
                boards = ProductoModel.objects.using("ferretero").filter(
                    id__in=list(material_ids_set)
                )
                boards = list(boards)
                cache_set(boards_cache_key, boards)
            else:
                boards = cached_boards

            for board in boards:
                boards_legend.append({"id": board.id, "descripcion": board.descripcion})

        for panel in panels:
            if panel.edges:
                try:
                    edges_data = panel.edges
                    if isinstance(edges_data, dict):
                        for edge_config in edges_data.values():
                            if isinstance(edge_config, dict) and "value" in edge_config:
                                edge_value = edge_config.get("value")
                                if edge_value:
                                    panel_edge_ids_set.add(str(edge_value))
                except (TypeError, ValueError):
                    pass

        if edge_ids_set:
            edges_hash = hash(frozenset(edge_ids_set))
            edges_cache_key = f"edges_query:{edges_hash}"

            cached_edges = cache_get(edges_cache_key)
            if cached_edges is None:
                edges = ProductoModel.objects.using("ferretero").filter(
                    id__in=list(edge_ids_set)
                )
                edges = list(edges)
                cache_set(edges_cache_key, edges)
            else:
                edges = cached_edges

            labels = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            for idx, edge in enumerate(edges):
                if idx < len(labels):
                    edges_legend.append(
                        {
                            "label": labels[idx],
                            "id": edge.id,
                            "descripcion": edge.descripcion,
                        }
                    )

        if panel_edge_ids_set:
            panel_edges_hash = hash(frozenset(panel_edge_ids_set))
            panel_edges_cache_key = f"panel_edges_query:{panel_edges_hash}"

            cached_panel_edges = cache_get(panel_edges_cache_key)
            if cached_panel_edges is None:
                panel_edges = ProductoModel.objects.using("ferretero").filter(
                    id__in=list(panel_edge_ids_set)
                )
                panel_edges = list(panel_edges)
                cache_set(panel_edges_cache_key, panel_edges)
            else:
                panel_edges = cached_panel_edges

            for edge in panel_edges:
                board_edges_legend.append(
                    {"id": edge.id, "descripcion": edge.descripcion}
                )

        # Combinar tableros del API + paneles del proyecto
        # Cada tablero ocupa su propia página
        total_boards = len(boards_list)
        total_panels = len(panels_list)

        # Calcular páginas: tableros (1 por página) + paneles (varios por página)
        board_pages = total_boards
        panel_pages = max(1, (total_panels + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE) if total_panels > 0 else 0
        total_pages = board_pages + panel_pages

        # Crear lista de páginas para renderizar
        pages_list = []

        # Agregar páginas de tableros
        for board_idx, board in enumerate(boards_list):
            pages_list.append({
                "page_num": board_idx,
                "type": "board",
                "data": {
                    "boards": [board],
                    "panels": [],
                    "is_board_page": True,
                }
            })

        # Agregar páginas de paneles
        for page_idx in range(panel_pages):
            start_idx = page_idx * ROWS_PER_PAGE
            end_idx = min(start_idx + ROWS_PER_PAGE, total_panels)
            page_panels = panels_list[start_idx:end_idx]

            pages_list.append({
                "page_num": board_pages + page_idx,
                "type": "panel",
                "data": {
                    "boards": [],
                    "panels": page_panels,
                    "is_board_page": False,
                }
            })

        # Renderizar todas las páginas en un único SVG
        context = {
            "fecha": (
                project.created_at.astimezone(
                    timezone(timedelta(hours=-5))
                ).strftime("%d/%m/%Y %H:%M")
                if project.created_at
                else ""
            ),
            "name": (
                project.name
                if hasattr(project, "name")
                else f"Proyecto {project.id}"
            ),
            "project_id": project.id,
            "pedido_id": project.id,
            "pages_list": range(total_pages),
            "pages_data": pages_list,
            "edges_legend": edges_legend,
            "board_edges_legend": board_edges_legend,
            "boards_legend": boards_legend,
        }
        rendered_svg = render(request, "list.svg", context).content.decode("utf-8")

        # Convertir SVG a PDF con inkscape
        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = os.path.join(tmpdir, "document.svg")
            pdf_path = os.path.join(tmpdir, "conformidad.pdf")

            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(rendered_svg)
            """
            # Guardar en static para debug
            debug_svg_path = os.path.join("static", f"debug_conformidad_{project.id}.svg")
            with open(debug_svg_path, "w", encoding="utf-8") as f:
                f.write(rendered_svg)
            """

            inkscape = os.environ.get('INKSCAPE', r"C:\\core\\.bin\\inkscape\\bin\\inkscape.exe")
            subprocess.run(
                [
                    inkscape,
                    svg_path,
                    "--export-filename=" + pdf_path,
                    "--export-type=pdf",
                    "--pdf-poppler",
                ],
                check=True,
            )

            with open(pdf_path, "rb") as f:
                pdf_data = f.read()

        response = HttpResponse(pdf_data, content_type="application/pdf")
        response["Content-Disposition"] = f'filename="conformidad_{project.id}.pdf"'
        return response


class ConformityPDFView(View):

    def get(self, request, optimization, project):
        optimization = OptimizationModel.objects.filter(pk=optimization).first()
        if not optimization:
            return HttpResponse("Optimización no encontrada", status=404)
        
        project = ProjectModel.objects.filter(pk=project).first()
        if not project:
            return HttpResponse("Proyecto no encontrado", status=404)

        # Obtener tableros del API optimizer
        boards_by_paiyno = {}#fetch_optimizer_boards(id)

        # Preparar tableros con información de productos
        boards_list = []
        for board_idx, (paiyno, outrecs) in enumerate(boards_by_paiyno.items()):
            if outrecs:
                color_id = outrecs[0].get("color")
                board_info = get_board_product_info(color_id, True)
                pieces = get_panel_pieces_by_board(outrecs, id)
                board_data = {
                    "paiyno": paiyno,
                    "board_width": board_info.get("largo", 2440),
                    "board_height": board_info.get("ancho", 2150),
                    "board_info": board_info,
                    "outrecs": outrecs,
                    "pieces": pieces,
                    "drawing_group": build_board_svg_group({
                        "board_width": board_info.get("largo", 2440),
                        "board_height": board_info.get("ancho", 2150),
                        "board_info": board_info,
                        "outrecs": outrecs,
                    }, board_idx, id),
                }
                boards_list.append(board_data)

        # Obtener paneles agrupados del proyecto
        grouped_panels, material_map = get_grouped_panels(project, True)

        # Preparar lista de paneles con dibujos
        panels_list = []
        for key, group in grouped_panels.items():
            group["drawing_group"] = build_panel_svg_group(group, x=0, y=0)
            panels_list.append(group)

        panels_list.reverse()

        # Obtener leyenda de cantos
        edges_legend = []
        board_edges_legend = []
        boards_legend = []
        edge_ids_set = set()
        panel_edge_ids_set = set()

        if project.edges:
            for edge_id in project.edges:
                if edge_id:
                    edge_ids_set.add(str(edge_id))

        panels = PanelModel.objects.filter(project=project)
        material_ids_set = set()
        for panel in panels:
            if panel.material:
                material_ids_set.add(str(panel.material))

        if material_ids_set:
            # Crear hash para este batch de materiales
            boards_hash = hash(frozenset(material_ids_set))
            boards_cache_key = f"boards_query:{boards_hash}"

            cached_boards = cache_get(boards_cache_key)
            if cached_boards is None:
                boards = ProductoModel.objects.using("ferretero").filter(
                    clave__in=list(material_ids_set)
                )
                boards = list(boards)
                cache_set(boards_cache_key, boards)
            else:
                boards = cached_boards

            for board in boards:
                boards_legend.append({"id": board.clave, "descripcion": board.descripcion})

        for panel in panels:
            if panel.edges:
                try:
                    edges_data = panel.edges
                    if isinstance(edges_data, dict):
                        for edge_config in edges_data.values():
                            if isinstance(edge_config, dict) and "value" in edge_config:
                                edge_value = edge_config.get("value")
                                if edge_value:
                                    panel_edge_ids_set.add(str(edge_value))
                except (TypeError, ValueError):
                    pass

        if edge_ids_set:
            edges_hash = hash(frozenset(edge_ids_set))
            edges_cache_key = f"edges_query:{edges_hash}"

            cached_edges = cache_get(edges_cache_key)
            if cached_edges is None:
                edges = ProductoModel.objects.using("ferretero").filter(
                    id__in=list(edge_ids_set)
                )
                edges = list(edges)
                cache_set(edges_cache_key, edges)
            else:
                edges = cached_edges

            labels = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            for idx, edge in enumerate(edges):
                if idx < len(labels):
                    edges_legend.append(
                        {
                            "label": labels[idx],
                            "id": edge.id,
                            "descripcion": edge.descripcion,
                        }
                    )

        if panel_edge_ids_set:
            panel_edges_hash = hash(frozenset(panel_edge_ids_set))
            panel_edges_cache_key = f"panel_edges_query:{panel_edges_hash}"

            cached_panel_edges = cache_get(panel_edges_cache_key)
            if cached_panel_edges is None:
                panel_edges = ProductoModel.objects.using("ferretero").filter(
                    id__in=list(panel_edge_ids_set)
                )
                panel_edges = list(panel_edges)
                cache_set(panel_edges_cache_key, panel_edges)
            else:
                panel_edges = cached_panel_edges

            for edge in panel_edges:
                board_edges_legend.append(
                    {"id": edge.id, "descripcion": edge.descripcion}
                )

        # Combinar tableros del API + paneles del proyecto
        # Cada tablero ocupa su propia página
        total_boards = len(boards_list)
        total_panels = len(panels_list)

        # Calcular páginas: tableros (1 por página) + paneles (varios por página)
        board_pages = total_boards
        panel_pages = max(1, (total_panels + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE) if total_panels > 0 else 0
        total_pages = board_pages + panel_pages

        # Crear lista de páginas para renderizar
        pages_list = []

        # Agregar páginas de tableros
        for board_idx, board in enumerate(boards_list):
            pages_list.append({
                "page_num": board_idx,
                "type": "board",
                "data": {
                    "boards": [board],
                    "panels": [],
                    "is_board_page": True,
                }
            })

        # Agregar páginas de paneles
        for page_idx in range(panel_pages):
            start_idx = page_idx * ROWS_PER_PAGE
            end_idx = min(start_idx + ROWS_PER_PAGE, total_panels)
            page_panels = panels_list[start_idx:end_idx]

            pages_list.append({
                "page_num": board_pages + page_idx,
                "type": "panel",
                "data": {
                    "boards": [],
                    "panels": page_panels,
                    "is_board_page": False,
                }
            })

        # Renderizar todas las páginas en un único SVG
        context = {
            "fecha": (
                project.created_at.astimezone(
                    timezone(timedelta(hours=-5))
                ).strftime("%d/%m/%Y %H:%M")
                if project.created_at
                else ""
            ),
            "name": (
                project.name
                if hasattr(project, "name")
                else f"Proyecto {project.id}"
            ),
            "project_id": project.id,
            "pedido_id": project.id,
            "pages_list": range(total_pages),
            "pages_data": pages_list,
            "edges_legend": edges_legend,
            "board_edges_legend": board_edges_legend,
            "boards_legend": boards_legend,
        }
        rendered_svg = render(request, "list.svg", context).content.decode("utf-8")

        # Convertir SVG a PDF con inkscape
        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = os.path.join(tmpdir, "document.svg")
            pdf_path = os.path.join(tmpdir, "conformidad.pdf")

            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(rendered_svg)
            """
            # Guardar en static para debug
            debug_svg_path = os.path.join("static", f"debug_conformidad_{project.id}.svg")
            with open(debug_svg_path, "w", encoding="utf-8") as f:
                f.write(rendered_svg)
            """

            inkscape = os.environ.get('INKSCAPE', r"C:\\core\\.bin\\inkscape\\bin\\inkscape.exe")
            subprocess.run(
                [
                    inkscape,
                    svg_path,
                    "--export-filename=" + pdf_path,
                    "--export-type=pdf",
                    "--pdf-poppler",
                ],
                check=True,
            )

            with open(pdf_path, "rb") as f:
                pdf_data = f.read()

        response = HttpResponse(pdf_data, content_type="application/pdf")
        response["Content-Disposition"] = f'filename="conformidad_{project.id}.pdf"'
        return response

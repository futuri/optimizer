from celery import shared_task
from optimization.models.optimization import Optimization as OptimizationModel
import os
from django.template.loader import render_to_string
from sale.models.bdferreteria import Producto as ProductoModel
from project.models.panel import Panel as PanelModel
from project.models.project import Project as ProjectModel
from optimization.models.optimization import Optimization as OptimizationModel
from project.utils.svg import build_panel_svg_group, build_board_svg_group
from project.utils.panel import cache_set, cache_get
from project.utils.board import BoardUtil
import subprocess
import tempfile
from datetime import timezone, timedelta
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from sale.models.bdferreteria import Pedido as PedidoModel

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

class ConformityTask:

    @shared_task(name="project.conformity.generate", queue="default")
    def generate(optimization_id, project_id):
        channel_layer = get_channel_layer()
        group_name = f"conformity_{optimization_id}_{project_id}"
        
        def send_progress(percentage, message):
            async_to_sync(channel_layer.group_send)(
                group_name,
                {
                    "type": "conformity_progress",
                    "percentage": percentage,
                    "message": message
                }
            )
        
        def send_complete(pdf_path):
            async_to_sync(channel_layer.group_send)(
                group_name,
                {
                    "type": "conformity_complete",
                    "pdf_path": pdf_path
                }
            )
        
        def send_error(message):
            async_to_sync(channel_layer.group_send)(
                group_name,
                {
                    "type": "conformity_error",
                    "message": message
                }
            )
        
        try:
            send_progress(0, "Validando optimización")
            optimization = OptimizationModel.objects.filter(pk=optimization_id).first()
            if not optimization:
                send_error("Optimización no encontrada")
                return None
            
            send_progress(5, "Validando proyecto")
            project = ProjectModel.objects.filter(pk=project_id).first()
            if not project:
                send_error("Proyecto no encontrado")
                return None

            send_progress(10, "Obteniendo tableros")
            boards_by_paiyno = BoardUtil.fetch_optimizer_boards(optimization_id)

            send_progress(20, "Preparando tableros")
            boards_list = []
            for board_idx, (paiyno, outrecs) in enumerate(boards_by_paiyno.items()):
                if outrecs:
                    clave = outrecs[0].color
                        
                    board_info = BoardUtil.get_board_product_info(clave)
                    pieces = BoardUtil.get_panel_pieces_by_board(outrecs, project_id)
                    board_data = {
                        "paiyno": paiyno,
                        "board_width": board_info.get("largo"),
                        "board_height": board_info.get("ancho"),
                        "board_info": board_info,
                        "outrecs": outrecs,
                        "pieces": pieces,
                        "drawing_group": build_board_svg_group({
                            "board_width": board_info.get("largo"),
                            "board_height": board_info.get("ancho"),
                            "board_info": board_info,
                            "outrecs": outrecs,
                        }, board_idx, project_id),
                    }

                    boards_list.append(board_data)

            send_progress(40, "Obteniendo paneles del proyecto")
            grouped_panels, material_map = BoardUtil.get_grouped_panels(project, True)

            send_progress(50, "Preparando paneles")
            panels_list = []
            for key, group in grouped_panels.items():
                group["drawing_group"] = build_panel_svg_group(group, x=0, y=0)
                panels_list.append(group)

            #panels_list.reverse()

            send_progress(60, "Obteniendo leyenda de cantos")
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
                boards_hash = hash(frozenset(material_ids_set))
                boards_cache_key = f"boards_query:{boards_hash}"

                cached_boards = cache_get(boards_cache_key)
                if cached_boards is None:
                    boards = ProductoModel.objects.using("ferretero").filter(
                        clave__in=list(material_ids_set),
                        estado=1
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
                        id__in=list(edge_ids_set),
                        estado=1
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
                                "canto": edge.canto,
                            }
                        )

            if panel_edge_ids_set:
                panel_edges_hash = hash(frozenset(panel_edge_ids_set))
                panel_edges_cache_key = f"panel_edges_query:{panel_edges_hash}"

                cached_panel_edges = cache_get(panel_edges_cache_key)
                if cached_panel_edges is None:
                    panel_edges = ProductoModel.objects.using("ferretero").filter(
                        id__in=list(panel_edge_ids_set),
                        estado=1
                    )
                    panel_edges = list(panel_edges)
                    cache_set(panel_edges_cache_key, panel_edges)
                else:
                    panel_edges = cached_panel_edges

                for edge in panel_edges:
                    board_edges_legend.append(
                        {"id": edge.id, "descripcion": edge.descripcion}
                    )

            send_progress(70, "Preparando páginas")
            total_boards = len(boards_list)
            total_panels = len(panels_list)

            board_pages = total_boards
            panel_pages = max(1, (total_panels + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE) if total_panels > 0 else 0
            total_pages = board_pages + panel_pages

            pages_list = []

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

            send_progress(80, "Renderizando SVG")

            pedido = PedidoModel.objects.using("ferretero").filter(proyecto_id=f"{optimization_id}-{project_id}").first()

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
                "pedido_id": f" COT-{pedido.id}" if pedido else None,
                "pages_list": range(total_pages),
                "pages_data": pages_list,
                "edges_legend": edges_legend,
                "board_edges_legend": board_edges_legend,
                "boards_legend": boards_legend,
            }
            rendered_svg = render_to_string("list.svg", context)

            send_progress(85, "Creando directorio PDF")
            pdf_dir = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), 'static', 'optimization', str(optimization_id))
            os.makedirs(pdf_dir, exist_ok=True)

            send_progress(90, "Convirtiendo SVG a PDF")
            with tempfile.TemporaryDirectory() as tmpdir:
                svg_path = os.path.join(tmpdir, "document.svg")
                pdf_path = os.path.join(pdf_dir, f"{project_id}.pdf")

                with open(svg_path, "w", encoding="utf-8") as f:
                    f.write(rendered_svg)

                # Guardar en static para debug
                #debug_svg_path = os.path.join("static", f"debug_conformidad_{project.id}.svg")
                #with open(debug_svg_path, "w", encoding="utf-8") as f:
                #    f.write(rendered_svg)
                        
                inkscape = os.environ.get('INKSCAPE', r"C:\\core\\.bin\\inkscape\\bin\\inkscape.exe")

                try:
                    subprocess.run(
                        [
                            inkscape,
                            svg_path,
                            "--export-filename=" + pdf_path,
                            "--export-type=pdf",
                        ],
                        check=True
                    )
                except subprocess.CalledProcessError as e:
                    send_error("Error al ejecutar Inkscape")
                    return None
            
            send_progress(100, "PDF generado exitosamente")
            send_complete(pdf_path)
            return pdf_path
        
        except Exception as e:
            send_error(f"Error: {str(e)}")
            return None


from optimization.models.optimization import Optimization as OptimizationModel
from django.conf import settings
from pathlib import Path
import re
import html
import subprocess
from typing import Dict, Tuple, List, Set
from sale.models.bdferreteria import Producto
from django.template import Template, Context
import os

PADDING = 30
EDGE_SEPARATION = 15
BASE_STROKE = "#3498db"
THICK_EDGE_STROKE = "#0011FF"
THIN_EDGE_STROKE = "#FF0000"
EDGE_STROKE = "#585858"
BACKGROUND = "#ffffff"

class EdgesUtil:

    @staticmethod
    def parse_dimensions(board: Dict) -> Tuple[float, float]:
        dims = board.get('dimensions') or {}
        width = dims.get('width') or dims.get('w') or 0
        height = dims.get('depth') or dims.get('height') or dims.get('h') or 0
        try:
            width = float(width)
        except Exception:
            width = 0.0
        try:
            height = float(height)
        except Exception:
            height = 0.0
        return width, height

    @staticmethod
    def compute_viewbox(width: float, height: float) -> Tuple[float, float, float, float]:
        extra = EDGE_SEPARATION
        vb_x = -(PADDING + extra)
        vb_y = -(PADDING + extra)
        vb_w = width + 2 * (PADDING + extra)
        vb_h = height + 2 * (PADDING + extra)
        return vb_x, vb_y, vb_w, vb_h

    @staticmethod
    def build_edge_offset_map() -> Dict[str, Tuple[int, int]]:
        # Este mapeo será dinámico basado en la orientación de cada edge
        # Se calculará en render_edge_group() 
        return {}

    @staticmethod
    def extract_text_position(figure_raw: str, label: str) -> str:
        label = str(label).strip()
        if not label:
            return ''
        line_match = re.search(r'<line[^>]*x1="([0-9+\-.]+)"[^>]*y1="([0-9+\-.]+)"[^>]*x2="([0-9+\-.]+)"[^>]*y2="([0-9+\-.]+)"', figure_raw)
        if line_match:
            x1, y1, x2, y2 = map(float, line_match.groups())
            cx = (x1 + x2) / 2.0
            cy = (y1 + y2) / 2.0
            if abs(x1 - x2) < 1e-6:
                return (
                    f'<text x="{cx}" y="{cy}" font-size="14" '
                    f'text-anchor="middle" dominant-baseline="middle" '
                    f'transform="rotate(-90 {cx} {cy})">{html.escape(label)}</text>'
                )
            return (
                f'<text x="{cx}" y="{cy - 5}" font-size="14" '
                f'text-anchor="middle" dominant-baseline="central">{html.escape(label)}</text>'
            )
        path_match = re.search(r'<path[^>]*d="M\s*([0-9+\-.]+)\s+([0-9+\-.]+).*?([0-9+\-.]+)\s+([0-9+\-.]+)"', figure_raw)
        if path_match:
            sx, sy, ex, ey = map(float, path_match.groups())
            cx = (sx + ex) / 2.0
            cy = (sy + ey) / 2.0
            return (
                f'<text x="{cx}" y="{cy - 5}" font-size="14" '
                f'text-anchor="middle" dominant-baseline="central">{html.escape(label)}</text>'
            )
        return ''

    @staticmethod
    def calculate_edge_offset(figure_raw: str) -> Tuple[int, int]:
        """
        Calcula el offset dinámicamente basado en la orientación del edge.
        - Líneas horizontales: se mueven verticalmente
        - Líneas verticales: se mueven horizontalmente  
        - Curves/paths: se analizan para determinar orientación principal
        """
        # Analizar si es una línea
        line_match = re.search(r'<line[^>]*x1="([0-9+\-.]+)"[^>]*y1="([0-9+\-.]+)"[^>]*x2="([0-9+\-.]+)"[^>]*y2="([0-9+\-.]+)"', figure_raw)
        if line_match:
            x1, y1, x2, y2 = map(float, line_match.groups())
            
            # Determinar si es línea horizontal o vertical
            dx_line = abs(x2 - x1)
            dy_line = abs(y2 - y1)
            
            if dx_line > dy_line:  # Línea más horizontal
                # Mover perpendicular (verticalmente)
                return (0, -EDGE_SEPARATION)
            else:  # Línea más vertical
                # Mover perpendicular (horizontalmente) 
                # Determinar dirección basándose en posición
                if x1 == 0 or x2 == 0:  # Lado izquierdo
                    return (-EDGE_SEPARATION, 0)
                else:  # Lado derecho
                    return (EDGE_SEPARATION, 0)
        
        # Analizar si es un path (curva)
        path_match = re.search(r'<path[^>]*d="([^"]*)"', figure_raw)
        if path_match:
            path_data = path_match.group(1)
            
            # Extraer coordenadas del path
            coords = re.findall(r'([0-9+\-.]+)\s+([0-9+\-.]+)', path_data)
            if len(coords) >= 2:
                start_x, start_y = map(float, coords[0])
                end_x, end_y = map(float, coords[-1])
                
                # Determinar orientación principal de la curva
                dx_path = abs(end_x - start_x)
                dy_path = abs(end_y - start_y)
                
                if dx_path > dy_path:  # Curva más horizontal
                    return (0, -EDGE_SEPARATION)
                else:  # Curva más vertical
                    # Determinar lado basándose en coordenadas
                    avg_x = (start_x + end_x) / 2
                    if avg_x < 350:  # Lado izquierdo (valor aproximado)
                        return (-EDGE_SEPARATION, 0)
                    else:  # Lado derecho
                        return (EDGE_SEPARATION, 0)
        
        # Default: sin offset
        return (0, 0)

    @staticmethod
    def render_edge_group(edge_key: str, edge: Dict, offset_map: Dict[str, Tuple[int, int]], value_map: Dict[str, str]) -> str:
        figure_raw = edge.get('figure', '')
        
        # Calcular offset dinámicamente basado en la orientación del edge
        dx, dy = EdgesUtil.calculate_edge_offset(figure_raw)
        
        transform = f'transform="translate({dx},{dy})"' if (dx or dy) else ''
        original_value = str(edge.get('value', '')).strip()
        label = value_map.get(original_value, original_value)
        text_svg = EdgesUtil.extract_text_position(figure_raw, label)
        
        # Determinar color basado en el label
        label_upper = label.upper()
        if 'GRUESO' in label_upper:
            color = THICK_EDGE_STROKE
        elif 'DELGADO' in label_upper:
            color = THIN_EDGE_STROKE
        else:
            color = EDGE_STROKE
        
        return (
            f'<g class="edge edge-{edge_key}" {transform} stroke="{color}" '
            f'stroke-width="2" fill="none">{figure_raw}</g>'
            f'<g class="edge edge-{edge_key}" {transform} '
            f'fill="{color}">{text_svg}</g>'
        )

    @staticmethod
    def render_edges(edges: Dict[str, Dict], value_map: Dict[str, str]) -> List[str]:
        offset_map = EdgesUtil.build_edge_offset_map()
        groups = []
        for edge_key in sorted(edges.keys(), key=lambda k: int(k) if str(k).isdigit() else str(k)):
            groups.append(EdgesUtil.render_edge_group(edge_key, edges[edge_key], offset_map, value_map))
        return groups

    @staticmethod
    def build_value_map(boards: List[Dict]) -> Dict[str, str]:
        ids: Set[str] = set()
        for board in boards:
            special = (board or {}).get('special') or {}
            edges = (special.get('edges') or {}) if isinstance(special, dict) else {}
            for edge in edges.values():
                val = str(edge.get('value', '')).strip()
                if val:
                    ids.add(val)
        if not ids:
            return {}
        int_ids = []
        for v in ids:
            try:
                int_ids.append(int(v))
            except ValueError:
                continue
        if not int_ids:
            return {}
        productos = Producto.objects.using('ferretero').filter(pk__in=int_ids).values('id', 'descripcion')
        value_map: Dict[str, str] = {}
        try:
            for p in productos:
                value_map[str(p['id'])] = p.get('descripcion') or ''
        except Exception:
            for v in int_ids:
                value_map[str(v)] = str(v)
        return value_map

    @staticmethod
    def generate(optimization) -> List[Dict]:
        data = optimization.params
        project_id = data.get('project', {}).get('id', 'unknown')
        boards = data.get('boards', []) or []
        tmp_dir = Path(settings.BASE_DIR) / 'static' / 'tmp'
        tmp_dir.mkdir(parents=True, exist_ok=True)
        value_map = EdgesUtil.build_value_map(boards)
        created: List[Dict] = []
        for idx, board in enumerate(boards):
            special = (board or {}).get('special') or {}
            edges = (special.get('edges') or {}) if isinstance(special, dict) else {}
            if not edges:
                continue
            figure_d = board.get('figure', '').strip()
            width, height = EdgesUtil.parse_dimensions(board)
            vb_x, vb_y, vb_w, vb_h = EdgesUtil.compute_viewbox(width, height)
            base_path_svg = f'<path d="{figure_d}" fill="none" stroke="{BASE_STROKE}" stroke-width="2" />'
            edge_groups = EdgesUtil.render_edges(edges, value_map)
            edges_render = "\n    ".join(edge_groups)
            svg_content = (
                '  <g id="board">'
                f'    {base_path_svg}'
                '  </g>'
                '  <g id="edges">'
                f'    {edges_render}'
                '  </g>'
            )
            #out_name = f'project_{project_id}_board_{idx}.svg'
            #out_path = tmp_dir / out_name
            #out_path.write_text(svg_content, encoding='utf-8')
            created.append({
                'svg': svg_content,
                'name': board.get('name', ''),
                'quantity': board.get('quantity', 1),
                'material': board.get('material'),
                'dimensions': board.get('dimensions')
            })
        return created

    @staticmethod
    def pdf(optimization):
        print("Generating edges PDF...")
        if not (optimization and optimization.params):
            print("No optimization or params provided")
            return ""

        #GENERO DIagramas de cantos
        files = EdgesUtil.generate(optimization)
        print(f"Generated {len(files)} edge diagrams")
        # Dividir en 4 partes
        def group_by_four(items: List[Dict]) -> List[List[Dict]]:
            if len(items) <= 4:
                return [items]
            return [items[i:i+4] for i in range(0, len(items), 4)]

        files_groups = group_by_four(files)

        # Cargar el template SVG
        svg_path = os.path.join(settings.BASE_DIR, 'static', 'templates', 'edges.svg')
        
        with open(svg_path, 'r', encoding='utf-8') as file:
            svg_content = file.read()
        
        # Lista de archivos PDF generados
        pdf_files = []
        # Lista de archivos temporales para eliminar
        temp_files = []
        print("Converting SVGs to PDFs...")
        for page_index, files in enumerate(files_groups):
            # Crear template de Django
            template = Template(svg_content)

            # Datos para renderizar
            context = Context({
                'name': optimization.name,
                'project_id': optimization.project,
                'created_at': optimization.created_at,
                'status': optimization.status,
                'success': optimization.success,
                'order': optimization.order,
                'params': optimization.params,
                'files': files
            })
            
            # Renderizar template
            rendered_svg = template.render(context)
            
            # Crear archivo SVG temporal para esta página
            out_svg_path = os.path.join(settings.BASE_DIR, 'static', 'tmp', f'edges_optimization_{optimization.id}_page_{page_index}.svg')
            temp_files.append(out_svg_path)
            with open(out_svg_path, 'w', encoding='utf-8') as out_file:
                out_file.write(rendered_svg)
            
            # Convertir SVG a PDF usando Inkscape
            out_pdf_path = os.path.join(settings.BASE_DIR, 'static', 'tmp', f'edges_optimization_{optimization.id}_page_{page_index}.pdf')
            temp_files.append(out_pdf_path)
            
            try:
                print(f"Converting page {page_index} SVG to PDF con inkscape")
                inkscape_path = os.environ.get('INKSCAPE', r'C:\core\.bin\inkscape\bin\inkscape.exe')
                subprocess.run([
                    inkscape_path,
                    '--export-type=pdf',
                    f'--export-filename={out_pdf_path}',
                    out_svg_path
                ], check=True, capture_output=True)
                pdf_files.append(out_pdf_path)
            except Exception as e:
                print(f"Error al convertir SVG a PDF para la página {page_index}: {e}")
        
        print(f"Converted {len(pdf_files)} PDFs from SVGs")
        # Unir todos los PDFs en uno solo si hay más de uno
        if len(pdf_files) >= 1:
            print("Merging PDFs into a single document...")
            # Crear directorio si no existe
            project_dir = os.path.join(settings.BASE_DIR, 'static', 'projects', optimization.project)
            os.makedirs(project_dir, exist_ok=True)
            final_pdf_path = os.path.join(project_dir, f'{optimization.project}_edges.pdf')
            try:
                # Usar pdftk o similar para unir PDFs
                # Como alternativa, usar PyPDF2 o similar
                import PyPDF2
                
                with open(final_pdf_path, 'wb') as output_pdf:
                    pdf_writer = PyPDF2.PdfWriter()
                    
                    for pdf_file in pdf_files:
                        with open(pdf_file, 'rb') as input_pdf:
                            pdf_reader = PyPDF2.PdfReader(input_pdf)
                            for page in pdf_reader.pages:
                                pdf_writer.add_page(page)
                    
                    pdf_writer.write(output_pdf)
                
                # Eliminar archivos temporales
                """
                for temp_file in temp_files:
                    try:
                        if os.path.exists(temp_file):
                            os.remove(temp_file)
                    except Exception:
                        pass
                """
                return final_pdf_path
            except Exception as e:
                print(f"Error al unir PDFs: {e}")
                # Eliminar archivos temporales en caso de error
                for temp_file in temp_files:
                    try:
                        if os.path.exists(temp_file):
                            os.remove(temp_file)
                    except Exception:
                        pass
                return pdf_files[0] if pdf_files else ""
        
        # Eliminar archivos temporales cuando solo hay un PDF
        """
        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception:
                pass
        """
        return pdf_files[0] if pdf_files else ""

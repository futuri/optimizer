from django.core.management.base import BaseCommand
from optimization.models.optimization import Optimization as OptimizationModel
from django.template import Template, Context
from django.conf import settings
from pathlib import Path
import re
import html
from typing import Dict, Tuple, List, Set
from sale.models.bdferreteria import Producto

PADDING = 30
EDGE_SEPARATION = 15  # separación exterior entre el path principal y cada edge
BASE_STROKE = "#3498db"
EDGE_STROKE = "#e74c3c"
BACKGROUND = "#ffffff"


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


def compute_viewbox(width: float, height: float) -> Tuple[float, float, float, float]:
    extra = EDGE_SEPARATION
    vb_x = -(PADDING + extra)
    vb_y = -(PADDING + extra)
    vb_w = width + 2 * (PADDING + extra)
    vb_h = height + 2 * (PADDING + extra)
    return vb_x, vb_y, vb_w, vb_h


def build_edge_offset_map() -> Dict[str, Tuple[int, int]]:
    return {
        '0': (0, -EDGE_SEPARATION),
        '1': (EDGE_SEPARATION, 0),
        '2': (EDGE_SEPARATION, EDGE_SEPARATION),
        '3': (0, EDGE_SEPARATION),
        '4': (-EDGE_SEPARATION, 0),
    }


def extract_text_position(figure_raw: str, label: str) -> str:
    label = str(label).strip()
    if not label:
        return ''
    line_match = re.search(r'<line[^>]*x1="([0-9+\-.]+)"[^>]*y1="([0-9+\-.]+)"[^>]*x2="([0-9+\-.]+)"[^>]*y2="([0-9+\-.]+)"', figure_raw)
    if line_match:
        x1, y1, x2, y2 = map(float, line_match.groups())
        cx = (x1 + x2) / 2.0
        cy = (y1 + y2) / 2.0
        if abs(x1 - x2) < 1e-6:  # vertical
            return (
                f'<text x="{cx}" y="{cy}" font-size="14" fill="#2c3e50" '
                f'text-anchor="middle" dominant-baseline="middle" '
                f'transform="rotate(-90 {cx} {cy})">{html.escape(label)}</text>'
            )
        return (
            f'<text x="{cx}" y="{cy - 5}" font-size="14" fill="#2c3e50" '
            f'text-anchor="middle" dominant-baseline="central">{html.escape(label)}</text>'
        )
    path_match = re.search(r'<path[^>]*d="M\s*([0-9+\-.]+)\s+([0-9+\-.]+).*?([0-9+\-.]+)\s+([0-9+\-.]+)"', figure_raw)
    if path_match:
        sx, sy, ex, ey = map(float, path_match.groups())
        cx = (sx + ex) / 2.0
        cy = (sy + ey) / 2.0
        return (
            f'<text x="{cx}" y="{cy - 5}" font-size="14" fill="#2c3e50" '
            f'text-anchor="middle" dominant-baseline="central">{html.escape(label)}</text>'
        )
    return ''


def render_edge_group(edge_key: str, edge: Dict, offset_map: Dict[str, Tuple[int, int]], value_map: Dict[str, str]) -> str:
    figure_raw = edge.get('figure', '')
    dx, dy = offset_map.get(str(edge_key), (0, 0))
    transform = f'transform="translate({dx},{dy})"' if (dx or dy) else ''
    original_value = str(edge.get('value', '')).strip()
    label = value_map.get(original_value, original_value)
    text_svg = extract_text_position(figure_raw, label)
    return (
        f'<g class="edge edge-{edge_key}" {transform} stroke="{EDGE_STROKE}" '
        f'stroke-width="2" fill="none">{figure_raw}{text_svg}</g>'
    )


def render_edges(edges: Dict[str, Dict], value_map: Dict[str, str]) -> List[str]:
    offset_map = build_edge_offset_map()
    groups = []
    for edge_key in sorted(edges.keys(), key=lambda k: int(k) if str(k).isdigit() else str(k)):
        groups.append(render_edge_group(edge_key, edges[edge_key], offset_map, value_map))
    return groups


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
    # Convertir a enteros válidos
    int_ids = []
    for v in ids:
        try:
            int_ids.append(int(v))
        except ValueError:
            continue
    if not int_ids:
        return {}
    productos = Producto.objects.using('ferretero').filter(pk__in=int_ids).values('id', 'descripcion')
    value_map = {}
    try:
        for p in productos:
            value_map[str(p['id'])] = p.get('descripcion') or ''
    except Exception:
        # Fallback: dejar los ids sin traducir
        for v in int_ids:
            value_map[str(v)] = str(v)
    return value_map


class Command(BaseCommand):
    help = 'Generar svg'

    def handle(self, *args, **kwargs):
        optimization = OptimizationModel.objects.filter(id=227).first()
        if not (optimization and optimization.params):
            self.stdout.write(self.style.WARNING('Sin datos de optimización'))
            return

        data = optimization.params
        project_id = data.get('project', {}).get('id', 'unknown')
        boards = data.get('boards', []) or []
        tmp_dir = Path(settings.BASE_DIR) / 'static' / 'tmp'
        tmp_dir.mkdir(parents=True, exist_ok=True)

        value_map = build_value_map(boards)

        for idx, board in enumerate(boards):
            special = (board or {}).get('special') or {}
            edges = (special.get('edges') or {}) if isinstance(special, dict) else {}
            if not edges:
                continue

            figure_d = board.get('figure', '').strip()
            width, height = parse_dimensions(board)
            vb_x, vb_y, vb_w, vb_h = compute_viewbox(width, height)
            base_path_svg = f'<path d="{figure_d}" fill="none" stroke="{BASE_STROKE}" stroke-width="2" />'
            edge_groups = render_edges(edges, value_map)
            edges_render = "\n    ".join(edge_groups)
            svg_content = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_x} {vb_y} {vb_w} {vb_h}" '
                f'width="{vb_w}" height="{vb_h}" style="background:{BACKGROUND}">\n'
                '  <g id="board">\n'
                f'    {base_path_svg}\n'
                '  </g>\n'
                '  <g id="edges">\n'
                f'    {edges_render}\n'
                '  </g>\n'
                '</svg>'
            )

            out_name = f'project_{project_id}_board_{idx}.svg'
            out_path = tmp_dir / out_name
            out_path.write_text(svg_content, encoding='utf-8')

        self.stdout.write(self.style.SUCCESS('Check!'))


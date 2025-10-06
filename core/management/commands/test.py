from django.core.management.base import BaseCommand
from optimization.models.optimization import Optimization as OptimizationModel
from django.template import Template, Context
import os
import json
from django.conf import settings

class Command(BaseCommand):
    help = 'Generar svg'

    # Helpers reutilizables
    @staticmethod
    def _norm(v: float) -> float:
        return 0.0 if abs(v) < 1e-9 else v

    @staticmethod
    def _extract_line(figure: str):
        import re
        m = re.match(r'<line[^>]*x1="([^"]+)" y1="([^"]+)" x2="([^"]+)" y2="([^"]+)"', figure)
        if m:
            return tuple(map(float, m.groups()))
        return None

    @staticmethod
    def _extract_arc(figure: str):
        import re
        m = re.match(r'<path\s+d="M\s+([0-9.\-]+)\s+([0-9.\-]+)\s+A\s+([0-9.\-]+)\s+([0-9.\-]+)\s+0\s+([01])\s+([01])\s+([0-9.\-]+)\s+([0-9.\-]+)"', figure)
        if m:
            sx, sy, r1, r2, laf, sf, ex, ey = m.groups()
            return float(sx), float(sy), float(r1), float(r2), laf, sf, float(ex), float(ey)
        return None

    @staticmethod
    def _build_line_tag(x1, y1, x2, y2):
        n = Command._norm
        return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"></line>'

    @staticmethod
    def _offset_line(x1, y1, x2, y2, min_x, max_x, min_y, max_y, delta=5):
        # Horizontal
        if abs(y1 - y2) < 1e-9:
            if abs(y1 - min_y) < 1e-6:
                y1 -= delta; y2 -= delta
            elif abs(y1 - max_y) < 1e-6:
                y1 += delta; y2 += delta
        # Vertical
        elif abs(x1 - x2) < 1e-9:
            if abs(x1 - min_x) < 1e-6:
                x1 -= delta; x2 -= delta
            elif abs(x1 - max_x) < 1e-6:
                x1 += delta; x2 += delta
        return x1, y1, x2, y2

    @staticmethod
    def _offset_arc(sx, sy, r1, r2, ex, ey, max_x, max_y, delta=5):
        # Desplazar solo si inicia en borde derecho y termina en borde inferior
        if abs(sx - max_x) < 1e-6 and abs(ey - max_y) < 1e-6:
            sx += delta
            ey += delta
            r1 += delta
            r2 += delta
        return sx, sy, r1, r2, ex, ey

    @staticmethod
    def _text_element_from_line(x1, y1, x2, y2, value):
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        dx = x2 - x1
        dy = y2 - y1
        return Command._build_text(cx, cy, dx, dy, value)

    @staticmethod
    def _text_element_from_arc(sx, sy, ex, ey, value):
        cx = (sx + ex) / 2
        cy = (sy + ey) / 2
        dx = ex - sx
        dy = ey - sy
        length = (dx**2 + dy**2) ** 0.5 or 1
        nx = -dy / length
        ny = dx / length
        cx += nx * 12
        cy += ny * 12
        return Command._build_text(cx, cy, dx, dy, value)

    @staticmethod
    def _build_text(cx, cy, dx, dy, content):
        if abs(dx) < abs(dy):
            return f'<text transform="translate({cx} {cy}) rotate(-90)" font-size="12" fill="#666666" text-anchor="middle">{content}</text>'
        return f'<text x="{cx}" y="{cy}" font-size="12" fill="#666666" text-anchor="middle">{content}</text>'

    def handle(self, *args, **kwargs):
        optimization = OptimizationModel.objects.filter(id=226).first()
        
        if optimization and optimization.params:
            data = optimization.params
            project_id = data.get('project', {}).get('id', 'unknown')
            
            # Crear directorio si no existe
            tmp_dir = os.path.join(settings.BASE_DIR, 'static', 'tmp')
            os.makedirs(tmp_dir, exist_ok=True)
            
            for board_index, board in enumerate(data.get('boards', [])):
                if 'points' in board and board.get('special', {}).get('edges'):
                    self.generate_svg_from_board(board, project_id, board_index, tmp_dir)
        
        self.stdout.write(self.style.SUCCESS('Check!'))
    
    def generate_svg_from_board(self, board, project_id, board_index, tmp_dir):
        points = board['points']
        edges = board['special']['edges']
        
        norm = self._norm

        # Calcular bounding box con Y invertido
        all_x = []
        all_y = []
        for point in points:
            sx, sy = point['start']
            ex, ey = point['end']
            sy = -sy
            ey = -ey
            all_x.extend([sx, ex])
            all_y.extend([sy, ey])
        
        min_x, max_x = min(all_x), max(all_x)
        min_y, max_y = min(all_y), max(all_y)

        # Agregar padding
        padding = 30
        viewbox_x = min_x - padding
        viewbox_y = min_y - padding
        viewbox_width = (max_x - min_x) + (padding * 2)
        viewbox_height = (max_y - min_y) + (padding * 2)
        
        # Generar path del board
        # Invertir eje Y y normalizar -0.0
        first_start = points[0]['start']
        path_data = f"M {norm(first_start[0])} {norm(-first_start[1])}"

        for point in points:
            end_x = norm(point['end'][0])
            end_y = norm(-point['end'][1])
            if point['radius'] == 0:
                path_data += f" L {end_x} {end_y}"
            else:
                #large_arc = 1 if abs(point['radius']) > 180 else 0
                sweep = point['arcDirection']
                r = abs(point['radius'])
                path_data += f" A {r} {r} 0 0 {sweep} {end_x} {end_y}"
        
        path_data += " Z"
        
        # Iniciar SVG
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg viewBox="{viewbox_x} {viewbox_y} {viewbox_width} {viewbox_height}" xmlns="http://www.w3.org/2000/svg">
  <path d="{path_data}" stroke="#138fe8" stroke-width="2" fill="#f5f6f8"/>
'''
        
        # Agregar edges
        for edge_id, edge_data in edges.items():
            figure = edge_data.get('figure', '')
            value = edge_data.get('value', '')

            if figure:
                import re
                modified_figure = figure
                line_vals = self._extract_line(figure)
                arc_vals = None if line_vals else self._extract_arc(figure)
                if line_vals:
                    x1, y1, x2, y2 = self._offset_line(*line_vals, min_x, max_x, min_y, max_y)
                    modified_figure = self._build_line_tag(x1, y1, x2, y2)
                elif arc_vals:
                    sx, sy, r1, r2, laf, sf, ex, ey = arc_vals
                    sx, sy, r1, r2, ex, ey = self._offset_arc(sx, sy, r1, r2, ex, ey, max_x, max_y)
                    modified_figure = f'<path d="M {norm(sx)} {norm(sy)} A {norm(r1)} {norm(r2)} 0 {laf} {sf} {norm(ex)} {norm(ey)}"></path>'

                svg_content += f'  <g stroke="#888888" stroke-width="2" fill="none">\n'
                svg_content += f'    {modified_figure}\n'
                svg_content += f'  </g>\n'
                if line_vals:
                    x1, y1, x2, y2 = line_vals
                    x1, y1, x2, y2 = self._offset_line(x1, y1, x2, y2, min_x, max_x, min_y, max_y)
                    svg_content += '  ' + self._text_element_from_line(x1, y1, x2, y2, value) + '\n'
                elif arc_vals:
                    sx, sy, r1, r2, laf, sf, ex, ey = arc_vals
                    sx, sy, r1, r2, ex, ey = self._offset_arc(sx, sy, r1, r2, ex, ey, max_x, max_y)
                    svg_content += '  ' + self._text_element_from_arc(sx, sy, ex, ey, value) + '\n'
        
        svg_content += '</svg>'
        
        # Guardar archivo
        filename = f'project_{project_id}_board_{board_index}.svg'
        filepath = os.path.join(tmp_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        
        print(f"SVG generado: {filename}")
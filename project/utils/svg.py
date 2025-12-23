"""
Utilidades para generación de SVG de paneles
"""
from django.utils.html import escape
import re
import math

PANEL_BORDER_GAP_RATIO = 10
PANEL_EDGE_GAP_RATIO = 10
PANEL_SVG_WIDTH = 80
PANEL_SVG_HEIGHT = 80
PANEL_OUTLINE_STROKE_WIDTH = 2
PANEL_BORDER_STROKE_WIDTH = 2
PANEL_EDGE_STROKE_WIDTH = 2
PANEL_LABEL_FONT_SIZE = 150

# ViewBox normalizado para paneles en PDF
PANEL_VIEWBOX_WIDTH = 150
PANEL_VIEWBOX_HEIGHT = 100
PANEL_NORMALIZED_FONT_SIZE = 14


def extract_panel_key_letter(name):
    """Extrae la letra del identificador final (ej: 'Prueba #A' -> 'A')"""
    if not name:
        return None
    match = re.search(r'#([A-Za-z]+)$', str(name))
    return match.group(1) if match else None


def get_panel_cuts_by_key(panel_key, project_id):
    """Obtiene el SVG de cuts del panel usando key y project_id"""
    try:
        from project.models.panel import Panel as PanelModel
        panel = PanelModel.objects.filter(key=panel_key, project_id=project_id).first()
        if panel and panel.cuts:
            return str(panel.cuts).strip()
    except Exception:
        pass
    return None


def extract_svg_fragment(payload):
    """Extrae fragmentos SVG de estructuras anidadas"""
    if payload is None:
        return None
    if isinstance(payload, str):
        return payload.strip()
    if isinstance(payload, dict):
        for candidate in ("figure", "path", "d", "value"):
            fragment = payload.get(candidate)
            result = extract_svg_fragment(fragment)
            if result:
                return result
    if isinstance(payload, (list, tuple, set)):
        for item in payload:
            result = extract_svg_fragment(item)
            if result:
                return result
    return None


def build_label_element(x, y, text, anchor="middle", baseline="middle", width=None, height=None):
    return (
        f"<text x=\"{float(x):g}\" y=\"{float(y):g}\" "
        f"text-anchor=\"{anchor}\" dominant-baseline=\"{baseline}\" "
        f"font-size=\"{float(PANEL_NORMALIZED_FONT_SIZE):g}\" "
        f">{escape(text)}</text>"
    )


def parse_fragment_coords(fragment):
    """Parsea coordenadas de un fragmento SVG"""
    if not fragment:
        return None

    fragment_str = fragment.strip()

    if fragment_str.startswith("<line"):
        try:
            x1 = float(re.search(r'x1\s*=\s*"([^"]+)"', fragment_str).group(1))
            y1 = float(re.search(r'y1\s*=\s*"([^"]+)"', fragment_str).group(1))
            x2 = float(re.search(r'x2\s*=\s*"([^"]+)"', fragment_str).group(1))
            y2 = float(re.search(r'y2\s*=\s*"([^"]+)"', fragment_str).group(1))
            return x1, y1, x2, y2
        except AttributeError:
            return None

    numbers = re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", fragment_str)
    if len(numbers) >= 4:
        try:
            coords = [float(num) for num in numbers]
        except ValueError:
            return None
        return coords[0], coords[1], coords[-2], coords[-1]

    return None


def build_edge_label(fragment, label_text, fallback_center, width=None, height=None):
    """Construye etiqueta para un borde (edge)"""
    coords = parse_fragment_coords(fragment)
    if coords:
        x1, y1, x2, y2 = coords
        midpoint_x = (x1 + x2) / 2
        midpoint_y = (y1 + y2) / 2
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        if dx >= dy * 1.2:
            anchor = "middle"
            baseline = "hanging"
            midpoint_y -= 0
        elif dy >= dx * 1.2:
            anchor = "start"
            baseline = "middle"
            midpoint_x += 0
        else:
            anchor = "middle"
            baseline = "middle"
    else:
        midpoint_x, midpoint_y = fallback_center
        anchor = "middle"
        baseline = "middle"

    return build_label_element(midpoint_x, midpoint_y, str(label_text), anchor, baseline, width, height)


def get_color_for_banding(banding):
    """Genera un color basado en el banding: 0=plomo, 1-3=rojo, 4=azul"""
    try:
        banding_val = int(banding) if banding else 0
    except (ValueError, TypeError):
        banding_val = 0
    
    if banding_val == 0:
        return "#888888"
    elif banding_val in (1, 2, 3):
        return "#dc2626"
    elif banding_val == 4:
        return "#2563eb"
    return "#888888"


def build_border_elements(horizontal_span, vertical_span, borders, edges, depth=None, width=None, return_labels_separate=False):
    """Construye elementos SVG para bordes y cantos - cada línea con su propio color"""
    if edges:
        elements = []
        labels = []
        
        edge_gap = PANEL_EDGE_GAP_RATIO
        available_span = min(horizontal_span, vertical_span)
        if edge_gap * 2 >= available_span:
            edge_gap = max(0.0, available_span / 2 - 0.1)

        scale_x = 1.0
        scale_y = 1.0
        translate_x = 0.0
        translate_y = 0.0

        if horizontal_span > 0 and edge_gap > 0 and horizontal_span > edge_gap * 2:
            scale_x = (horizontal_span - 2 * edge_gap) / horizontal_span
            translate_x = edge_gap

        if vertical_span > 0 and edge_gap > 0 and vertical_span > edge_gap * 2:
            scale_y = (vertical_span - 2 * edge_gap) / vertical_span
            translate_y = edge_gap

        transform_parts = []
        if not (abs(scale_x - 1.0) < 1e-6 and abs(scale_y - 1.0) < 1e-6):
            transform_parts.append(f"scale({float(scale_x):g},{float(scale_y):g})")
        if not (abs(translate_x) < 1e-6 and abs(translate_y) < 1e-6):
            transform_parts.append(f"translate({float(translate_x):g},{float(translate_y):g})")

        transform_attr = f' transform="{" ".join(transform_parts)}"' if transform_parts else ""

        if isinstance(edges, dict):
            items = sorted(
                edges.items(),
                key=lambda item: int(item[0]) if str(item[0]).isdigit() else item[0],
            )
            for _, edge_payload in items:
                if isinstance(edge_payload, dict):
                    figure = edge_payload.get("figure")
                    banding = edge_payload.get("banding")
                    color = get_color_for_banding(banding)
                    
                    if figure:
                        element = f'<g fill="none" stroke="{color}" stroke-width="{float(PANEL_EDGE_STROKE_WIDTH):g}" vector-effect="non-scaling-stroke"{transform_attr}>{figure}</g>'
                        elements.append(element)
                    
                    label_value = edge_payload.get("thickness")
                    if label_value and figure:
                        labels.append(
                            build_edge_label(
                                figure,
                                label_value,
                                (horizontal_span / 2, vertical_span / 2),
                                depth,
                                width,
                            )
                        )
        else:
            for edge_payload in edges:
                if isinstance(edge_payload, dict):
                    figure = edge_payload.get("figure")
                    banding = edge_payload.get("banding")
                    color = get_color_for_banding(banding)
                    
                    if figure:
                        element = f'<g fill="none" stroke="{color}" stroke-width="{float(PANEL_EDGE_STROKE_WIDTH):g}" vector-effect="non-scaling-stroke"{transform_attr}>{figure}</g>'
                        elements.append(element)
                    
                    label_value = edge_payload.get("thickness")
                    if label_value and figure:
                        labels.append(
                            build_edge_label(
                                figure,
                                label_value,
                                (horizontal_span / 2, vertical_span / 2),
                                depth,
                                width,
                            )
                        )

        if elements:
            if return_labels_separate:
                return elements, labels
            groups = elements[:]
            if labels:
                groups.append(f'<g{transform_attr}>{"".join(labels)}</g>')
            return groups
        if return_labels_separate:
            return [], []
        return []

    if not borders:
        if return_labels_separate:
            return [], []
        return []

    try:
        horizontal = float(horizontal_span)
        vertical = float(vertical_span)
    except (TypeError, ValueError):
        if return_labels_separate:
            return [], []
        return []

    if horizontal <= 0 or vertical <= 0:
        if return_labels_separate:
            return [], []
        return []

    offset = PANEL_BORDER_GAP_RATIO
    max_offset = min(horizontal, vertical) / 3.0
    if offset * 2 >= min(horizontal, vertical):
        offset = max(2, max_offset)

    orientation_map = {
        "0": {
            "line": ((offset, offset), (horizontal - offset, offset)),
            "label_offset": (0, 14),
            "anchor": "middle",
            "baseline": "hanging",
        },
        "1": {
            "line": ((offset, vertical - offset), (horizontal - offset, vertical - offset)),
            "label_offset": (0, -8),
            "anchor": "middle",
            "baseline": "baseline",
        },
        "2": {
            "line": ((offset, offset), (offset, vertical - offset)),
            "label_offset": (10, 0),
            "anchor": "start",
            "baseline": "middle",
        },
        "3": {
            "line": ((horizontal - offset, offset), (horizontal - offset, vertical - offset)),
            "label_offset": (-10, 0),
            "anchor": "end",
            "baseline": "middle",
        },
    }

    elements = []
    labels = []
    if isinstance(borders, dict):
        items = borders.items()
    else:
        items = enumerate(borders)

    for key, border in items:
        orientation = str(key)
        if orientation not in orientation_map:
            continue
        orientation_meta = orientation_map[orientation]
        start, end = orientation_meta["line"]
        start_x, start_y = start
        end_x, end_y = end
        
        banding = None
        if isinstance(border, dict):
            banding = border.get("banding")
        
        color = get_color_for_banding(banding)
        
        line_element = (
            f'<line x1="{float(start_x):g}" y1="{float(start_y):g}" '
            f'x2="{float(end_x):g}" y2="{float(end_y):g}" '
            f'fill="none" stroke="{color}" stroke-width="{float(PANEL_BORDER_STROKE_WIDTH):g}" vector-effect="non-scaling-stroke"></line>'
        )
        elements.append(line_element)

        label_text = None
        if isinstance(border, dict):
            label_text = border.get("thickness") or border.get("value")
        elif border is not None:
            label_text = str(border)

        if label_text:
            midpoint_x = (start_x + end_x) / 2 + orientation_meta["label_offset"][0]
            midpoint_y = (start_y + end_y) / 2 + orientation_meta["label_offset"][1]
            labels.append(
                build_label_element(
                    midpoint_x,
                    midpoint_y,
                    str(label_text),
                    orientation_meta["anchor"],
                    orientation_meta["baseline"],
                    depth,
                    width,
                )
            )

    if not elements:
        if return_labels_separate:
            return [], []
        return []

    if return_labels_separate:
        return elements, labels

    groups = elements[:]
    if labels:
        groups.append('<g>' + "".join(labels) + "</g>")

    return groups


def build_panel_svg_group(group, x=0, y=0, normalize=True):
    """Construye grupo SVG de un panel sin wrapper <svg>, para insertar en documento mayor"""
    width_val = group.get("depth")
    depth_val = group.get("width")
    try:
        horizontal_span = float(width_val)
        vertical_span = float(depth_val)
    except (TypeError, ValueError):
        return ""

    if horizontal_span <= 0 or vertical_span <= 0:
        return ""

    # Calcular escala para normalizar al viewBox estándar
    if normalize:
        scale_x = PANEL_VIEWBOX_WIDTH / horizontal_span
        scale_y = PANEL_VIEWBOX_HEIGHT / vertical_span
        scale = min(scale_x, scale_y)  # Mantener aspect ratio
        # Centrar en el viewBox
        offset_x = (PANEL_VIEWBOX_WIDTH - horizontal_span * scale) / 2
        offset_y = (PANEL_VIEWBOX_HEIGHT - vertical_span * scale) / 2
        transform = f'translate({offset_x:g},{offset_y:g}) scale({scale:g})'
    else:
        scale = 1.0
        offset_x = float(x)
        offset_y = float(y)
        transform = f'translate({offset_x:g},{offset_y:g})'

    elements = []
    path_data = extract_svg_fragment(group.get("cuts"))

    # Grupo con transform para posicionar y escalar (solo geometría)
    group_tag = f'<g transform="{transform}">'

    if path_data:
        elements.append(
            f"<path d=\"{path_data}\" fill=\"none\" stroke=\"#1f2937\" stroke-width=\"{float(PANEL_OUTLINE_STROKE_WIDTH):g}\" vector-effect=\"non-scaling-stroke\"></path>"
        )
    else:
        elements.append(
            f"<rect x=\"0\" y=\"0\" width=\"{float(horizontal_span):g}\" "
            f"height=\"{float(vertical_span):g}\" fill=\"none\" stroke=\"#1f2937\" stroke-width=\"{float(PANEL_OUTLINE_STROKE_WIDTH):g}\" vector-effect=\"non-scaling-stroke\"></rect>"
        )

    # Obtener elementos y labels separados
    border_elements, labels = build_border_elements(
        horizontal_span,
        vertical_span,
        group.get("borders"),
        group.get("edges"),
        group.get("depth"),
        group.get("width"),
        return_labels_separate=True,
    )
    elements.extend(border_elements)

    # Cerrar grupo de geometría escalada
    geometry_svg = group_tag + "".join(elements) + "</g>"

    # Labels fuera del transform, con coordenadas transformadas manualmente
    if labels and normalize:
        transformed_labels = []
        for label in labels:
            # Extraer x, y del label y transformarlos
            import re as re_module
            x_match = re_module.search(r'x="([^"]+)"', label)
            y_match = re_module.search(r'y="([^"]+)"', label)
            if x_match and y_match:
                orig_x = float(x_match.group(1))
                orig_y = float(y_match.group(1))
                new_x = offset_x + orig_x * scale
                new_y = offset_y + orig_y * scale
                new_label = re_module.sub(r'x="[^"]+"', f'x="{new_x:g}"', label)
                new_label = re_module.sub(r'y="[^"]+"', f'y="{new_y:g}"', new_label)
                transformed_labels.append(new_label)
            else:
                transformed_labels.append(label)
        labels_svg = '<g>' + "".join(transformed_labels) + '</g>'
    elif labels:
        labels_svg = '<g>' + "".join(labels) + '</g>'
    else:
        labels_svg = ""

    return geometry_svg + labels_svg


def build_panel_svg(group):
    """Construye SVG completo de un panel (para vista web)"""
    width_val = group.get("depth")
    depth_val = group.get("width")
    try:
        horizontal_span = float(width_val)
        vertical_span = float(depth_val)
    except (TypeError, ValueError):
        return ""

    if horizontal_span <= 0 or vertical_span <= 0:
        return ""

    elements = []
    path_data = extract_svg_fragment(group.get("cuts"))

    if path_data:
        elements.append(
            f"<path d=\"{path_data}\" fill=\"none\" stroke=\"#1f2937\" stroke-width=\"{float(PANEL_OUTLINE_STROKE_WIDTH):g}\"></path>"
        )
    else:
        elements.append(
            f"<rect x=\"0\" y=\"0\" width=\"{float(horizontal_span):g}\" "
            f"height=\"{float(vertical_span):g}\" fill=\"none\" stroke=\"#1f2937\" stroke-width=\"{float(PANEL_OUTLINE_STROKE_WIDTH):g}\"></rect>"
        )

    elements.extend(
        build_border_elements(
            horizontal_span,
            vertical_span,
            group.get("borders"),
            group.get("edges"),
            group.get("depth"),
            group.get("width"),
        )
    )

    return (
        f"<svg viewBox=\"0 0 {float(horizontal_span):g} {float(vertical_span):g}\" "
        f"width=\"{float(PANEL_SVG_WIDTH):g}\" height=\"{float(PANEL_SVG_HEIGHT):g}\" "
        "preserveAspectRatio=\"xMidYMid meet\">"
        + "".join(elements)
        + "</svg>"
    )


def build_outrec_rect(outrec, board_width, board_height, project_id=None):
    """Construye rectángulo de pieza (outrec) con rotación según bitxuanzhuan"""
    width = float(outrec.width)
    height = float(outrec.height)
    x = float(outrec.x)
    y = float(outrec.y)
    bitxuanzhuan = int(outrec.bitxuanzhuan)
    name = outrec.name

    center_x = x + width / 2
    center_y = y + height / 2

    rotation = 0
    if bitxuanzhuan == -1:
        rotation = -90

    # Intentar extraer cuts del panel por clave
    panel_key = extract_panel_key_letter(name) if project_id else None
    path_data = None
    if panel_key:
        path_data = get_panel_cuts_by_key(panel_key, project_id)

    # Construir transform con rotación
    transform_parts = []
    if rotation != 0:
        transform_parts.append(f"rotate({rotation} {center_x:g} {center_y:g})")

    # Si hay path_data, usar ese; si no, usar rectángulo
    if path_data:
        if x != 0 or y != 0:
            transform_parts.append(f"translate({x:g}, {y:g})")
        transform_attr = f' transform="{" ".join(transform_parts)}"' if transform_parts else ""
        shape = f'<path x="{x:g}" y="{y:g}" d="{path_data}" fill="white" stroke="#1f2937" stroke-width="1.5"{transform_attr}></path>'
    else:
        #transform_attr = f' transform="{" ".join(transform_parts)}"' if transform_parts else ""
        shape = f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="white" stroke="#1f2937" stroke-width="1.5"></rect>'
    
    label = f'<text x="{center_x:g}" y="{center_y - 6:g}" text-anchor="middle" dominant-baseline="middle" font-size="40" fill="#1f2937">{escape(name)}</text>'
    
    top_label = f'<text x="{center_x:g}" y="{y + 5:g}" text-anchor="middle" dominant-baseline="hanging" font-size="40" fill="#999">{int(width)}</text>'
    left_label = f'<text x="{x + 5:g}" y="{center_y:g}" text-anchor="start" dominant-baseline="middle" font-size="40" fill="#999">{int(height)}</text>'
    
    return shape + label + top_label + left_label


def build_board_svg_group(board_data, board_index, project_id=None):
    """Construye grupo SVG de un tablero con sus piezas (outrecs)"""
    board_width = float(board_data.get("board_width", 2440))
    board_height = float(board_data.get("board_height", 2150))
    outrecs = board_data.get("outrecs", [])

    elements = []
    elements.append(
        f'<rect x="0" y="0" width="{board_width:g}" height="{board_height:g}" fill="url(#diag-stripe)" stroke="#6c6a66" stroke-width="2"></rect>'
    )

    for outrec in outrecs:
        elements.append(build_outrec_rect(outrec, board_width, board_height, project_id))

    """
    board_info = board_data.get("board_info", {})
    info_text = f"{board_info.get('descripcion', 'Tablero')} (#{board_index + 1})"
    elements.append(
        f'<text x="10" y="20" font-size="40" fill="#010101" font-family="Google Sans Code">{escape(info_text)}</text>'
    )
    """

    return (
        f'<g id="board-{board_index}">'
        + "".join(elements)
        + "</g>"
    )

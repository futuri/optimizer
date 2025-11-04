
from collections import defaultdict
from html import escape
from typing import Dict, Iterable, Optional, Tuple

from sale.models.bdferreteria import Producto as ProductoModel


class BuildSVG:
    """Render rectangular layouts into simple SVG pages."""

    COLOR_CANVAS_MAP: Dict[int, Tuple[float, float]] = {591: (2440.0, 2150.0)}
    EDGE_COLOR_MAP: Dict[int, str] = {1: "#003cff", 2: "#003cff", 3: "#003cff", 4: "#ff0000"}
    EDGE_DEFAULT_COLOR: str = "#00b909"
    EDGE_STROKE_WIDTH: float = 3.0
    EDGE_INSET: float = 20.0
    EDGE_LABEL_FONT_SIZE: float = 50.0
    EDGE_LABEL_TEXT_OFFSET: float = 10.0

    @classmethod
    def generate(cls, items: Iterable[Dict]) -> Dict[int, str]:
        """Build SVG strings grouped by page and print the result."""
        items_list = [raw for raw in (items or []) if isinstance(raw, dict)]

        # Resolve canvas size from product linked to color if possible
        width, height = (2440.0, 2150.0)
        for item in items_list:
            color_value = item.get("Color")
            try:
                color_id = int(color_value)
            except (TypeError, ValueError):
                continue

            preset = cls.COLOR_CANVAS_MAP.get(color_id)
            if preset:
                width, height = preset
                break

            product = (
                ProductoModel.objects.using("ferretero")
                .filter(id=color_id)
                .values("largo", "ancho")
                .first()
            )
            if not product:
                continue

            largo, ancho = product.get("largo"), product.get("ancho")
            if largo is None or ancho is None:
                continue

            try:
                board_width = float(largo)
                board_height = float(ancho)
            except (TypeError, ValueError):
                continue

            if board_width > 0 and board_height > 0:
                width, height = board_width, board_height
                break

        # Group by page
        pages: Dict[int, list] = defaultdict(list)
        for raw in items_list:
            page = int(raw.get("PaiYNo", 0))
            pages[page].append(raw)

        if not pages:
            svg = cls._render_page([], width, height)
            print(svg)
            return {0: svg}

        # Render each page
        rendered = {}
        for page in sorted(pages):
            svg = cls._render_page(pages[page], width, height)
            print(svg)
            rendered[page] = svg
        return rendered

    @staticmethod
    def _render_page(items: Iterable[Dict], width: float, height: float) -> str:
        """Render a complete SVG page with all items."""
        header = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{width}mm" height="{height}mm" '
            f'viewBox="0 0 {width} {height}">\n'
            f'  <rect x="0" y="0" width="{width}" height="{height}" '
            f'fill="white" stroke="#999" stroke-width="1"/>\n'
        )

        body = []
        for item in items:
            # Extract and convert values
            try:
                x = float(item.get("X", 0))
                y = float(item.get("Y", 0))
                w = float(item.get("Width", 0))
                h = float(item.get("Height", 0))
            except (TypeError, ValueError):
                continue

            # Calculate rotation angle
            angle_map = {-1: -90, -2: 180, -3: 90}
            try:
                angle = angle_map.get(int(item.get("BitXuanZhuan", 0)), 0)
            except (TypeError, ValueError):
                angle = 0

            cx, cy = x + w / 2.0, y + h / 2.0
            transform = f' transform="rotate({angle} {cx} {cy})"' if angle else ""

            edge_values = BuildSVG._edge_annotations(item, w, h)

            # Build text labels
            name = escape(str(item.get("Name", "")).strip())
            #remark = escape(str(item.get("Remark2", "")).strip())
            text_lines = [name] if name else []
            #if remark:
            #    text_lines.append(remark)

            # Render text
            text_svg = ""
            if text_lines:
                font_size = 80
                line_height = font_size * 1.1
                start_y = cy - (line_height * len(text_lines)) / 2.0 + line_height * 0.8
                for idx, content in enumerate(text_lines):
                    text_y = start_y + idx * line_height
                    text_svg += (
                        f'    <text x="{cx}" y="{text_y}" font-family="Arial" '
                        f'font-size="{font_size}" text-anchor="middle" '
                        f'dominant-baseline="middle">{content}</text>\n'
                    )

            edge_svg = BuildSVG._render_edges(x, y, w, h, edge_values)

            body.append(
                f'  <g{transform}>\n'
                f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" '
                f'fill="none" stroke="#333" stroke-width="1"/>\n'
                f'{edge_svg}'
                f'{text_svg}'
                f'  </g>\n'
            )

        return f"{header}{''.join(body)}</svg>"

    @classmethod
    def _edge_annotations(cls, item: Dict, width: float, height: float) -> Dict[str, Optional[Tuple[int, str]]]:
        """Parse edge annotations from Remark2 into individual sides."""
        raw_remark = str(item.get("Remark2", "") or "")
        tokens = [token.strip() for token in raw_remark.replace(",", " ").split() if token.strip()]

        extracted: Dict[str, list] = {"long": [], "short": []}
        for token in tokens:
            if "-" not in token:
                continue
            orientation, value = token.split("-", 1)
            orientation = orientation.lower()
            if orientation not in extracted:
                continue
            try:
                value_int = int(value)
            except ValueError:
                continue
            extracted[orientation].append((value_int, f"{orientation}-{value_int}"))

        if width >= height:
            long_sides = ["top", "bottom"]
            short_sides = ["left", "right"]
        else:
            long_sides = ["left", "right"]
            short_sides = ["top", "bottom"]

        edges: Dict[str, Optional[Tuple[int, str]]] = {"top": None, "bottom": None, "left": None, "right": None}
        for sides, values in ((long_sides, extracted["long"]), (short_sides, extracted["short"])):
            for side, pair in zip(sides, values):
                edges[side] = pair

        return edges

    @classmethod
    def _edge_color(cls, info: Optional[Tuple[int, str]]) -> str:
        value = info[0] if info else None
        return cls.EDGE_COLOR_MAP.get(value, cls.EDGE_DEFAULT_COLOR)

    @classmethod
    def _render_edges(cls, x: float, y: float, width: float, height: float, edges: Dict[str, Optional[Tuple[int, str]]]) -> str:
        """Render colored edge lines based on provided annotations."""
        inset = cls.EDGE_INSET
        segments = {
            "top": (x + inset, y + inset, x + width - inset, y + inset),
            "bottom": (x + inset, y + height - inset, x + width - inset, y + height - inset),
            "left": (x + inset, y + inset, x + inset, y + height - inset),
            "right": (x + width - inset, y + inset, x + width - inset, y + height - inset),
        }

        svg_parts = []
        for side in ("top", "bottom", "left", "right"):
            x1, y1, x2, y2 = segments[side]
            color = cls._edge_color(edges.get(side))
            svg_parts.append(
                f'    <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                f'stroke="{color}" stroke-width="{cls.EDGE_STROKE_WIDTH}" stroke-linecap="square"/>'
                "\n"
            )

            if edges.get(side):
                _, label = edges[side]
                if label:
                    svg_parts.append(cls._edge_label_svg(side, label, x1, y1, x2, y2))

        return "".join(svg_parts)

    @classmethod
    def _edge_label_svg(cls, side: str, label: str, x1: float, y1: float, x2: float, y2: float) -> str:
        """Create SVG text describing the edge annotation."""
        label_escaped = escape(label)
        offset = cls.EDGE_LABEL_TEXT_OFFSET
        font_size = cls.EDGE_LABEL_FONT_SIZE
        if side in {"top", "bottom"}:
            center_x = (x1 + x2) / 2.0
            base_y = y1 if side == "top" else y1
            text_y = base_y + (offset if side == "top" else -offset)
            baseline = "middle"
            return (
                f'    <text x="{center_x}" y="{text_y}" font-family="Arial" '
                f'font-size="{font_size}" text-anchor="middle" dominant-baseline="{baseline}">{label_escaped}</text>\n'
            )

        center_y = (y1 + y2) / 2.0
        if side == "left":
            text_x = x1 + offset
            anchor = "start"
        else:
            text_x = x1 - offset
            anchor = "end"

        return (
            f'    <text x="{text_x}" y="{center_y}" font-family="Arial" '
            f'font-size="{font_size}" text-anchor="{anchor}" dominant-baseline="middle">{label_escaped}</text>\n'
        )

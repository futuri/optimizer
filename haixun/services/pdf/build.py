
from collections import defaultdict
from html import escape
from typing import Dict, Iterable, Tuple


class BuildSVG:
    """Render rectangular layouts into simple SVG pages."""

    COLOR_CANVAS_MAP: Dict[int, Tuple[float, float]] = {591: (2440.0, 2150.0)}

    @classmethod
    def generate(cls, items: Iterable[Dict]) -> Dict[int, str]:
        """Build SVG strings grouped by page and print the result."""
        items_list = [raw for raw in (items or []) if isinstance(raw, dict)]

        # Resolve canvas size from first item color or use default
        width, height = (2440.0, 2150.0)
        for item in items_list:
            try:
                color = int(item.get("Color"))
                if color in cls.COLOR_CANVAS_MAP:
                    width, height = cls.COLOR_CANVAS_MAP[color]
                    break
            except (TypeError, ValueError):
                continue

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

            # Build text labels
            name = escape(str(item.get("Name", "")).strip())
            remark = escape(str(item.get("Remark2", "")).strip())
            text_lines = [name] if name else []
            if remark:
                text_lines.append(remark)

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

            body.append(
                f'  <g{transform}>\n'
                f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" '
                f'fill="none" stroke="#333" stroke-width="1"/>\n'
                f'{text_svg}'
                f'  </g>\n'
            )

        return f"{header}{''.join(body)}</svg>"

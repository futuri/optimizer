from xml.etree.ElementTree import Element
from haixun.services.xml.point import Point

# TODO: Falta agregar el cutHeight, isLargestEdge y cutPositionSide
class Points:
    def __init__(self, raw: None):
        """
        raw ([(x1,y1),(x2,y2), arcDirection, radius], [...], ...),
        """
        self.points = []  # Inicializar la lista

        if raw is None:
            return

        for (x1, y1), (x2, y2), arc, rad, height in raw:

            arc_direction = "0"
            if str(rad) != "0":
                if str(arc) == "0":
                    arc_direction = "2"
                elif str(arc) == "1":
                    arc_direction = "1"


            attrs = {
                'startPoint': f"({x1},{y1},18)",
                'endPoint': f"({x2},{y2},18)",
                'center': "(0,0,0)",
                'radius': str(rad) if rad else "0",
                'arcDirection': arc_direction,
                'millingIndex': "0",
                'cutHeight': height,
                'cutPositionSide': "正面",
            }
            self.points.append(Point(**attrs))

    def to_elem(self):
        cont = Element('Points')
        for p in self.points:
            cont.append(p.to_elem())
        return cont
from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs

class Hole:
    def __init__(self, xy: tuple, diameter: float, depth: int, height: int = 18, direction: int = 1, positionSide: int = 0):
        x, y = xy
        #TODO: Falta entender los valores de direction y drillDirection, parece ser los movimientos para la cnc
        self.attrs = _filter_attrs({
            'point': f"({x},{y},{height})",
            'diameter': diameter,
            'depth': depth,
            'direction': direction,
            'positionSide': positionSide,
            'drillDirection': "(0,0,-1)" #"(0,0,-1)" if direction == 1 else "(0,-1,0)",
        })

    def to_elem(self):
        return Element('Hole', self.attrs)
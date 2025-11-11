from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs

class Hole:
    def __init__(
        self,
        point,
        diameter,
        depth,
        direction,
        positionSide,
        drillDirection,
        **_ignored
    ):
        #TODO: Falta entender los valores de direction y drillDirection, parece ser los movimientos para la cnc
        self.attrs = _filter_attrs({
            'point': point,
            'diameter': diameter,
            'depth': depth,
            'direction': direction,
            'positionSide': positionSide,
            'drillDirection': drillDirection,
        })

    def to_elem(self):
        return Element('Hole', self.attrs)
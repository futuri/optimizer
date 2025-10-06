from xml.etree.ElementTree import Element
from haixun.services.xml.hole import Hole

class Holes:
    def __init__(self, raw: None):
        # raw: [( (x,y), diameter, depth ), ... ]
        self.holes = []

        if raw is None:
            return

        for xy, dia, dep in raw:
            self.holes.append(Hole(xy, dia, dep))

    def to_elem(self):
        cont = Element('Holes')
        for h in self.holes:
            cont.append(h.to_elem())
        return cont
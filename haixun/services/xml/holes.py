from xml.etree.ElementTree import Element
from haixun.services.xml.hole import Hole

class Holes:
    def __init__(self, raw):
        # raw: iterable de dicts ya formateados para el XML
        self.holes = []

        if not raw:
            return

        for item in raw:
            self.holes.append(Hole(**item))

    def to_elem(self):
        cont = Element('Holes')
        for h in self.holes:
            cont.append(h.to_elem())
        return cont
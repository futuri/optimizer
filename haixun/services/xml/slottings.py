from xml.etree.ElementTree import Element
from haixun.services.xml.slotting import Slotting

class Slottings:
    def __init__(self, raws=None, drillDiameter=6):
        # raws ahora llega como iterables de dicts listos para el XML
        self.items = []

        if not raws:
            return

        for item in raws:
            self.items.append(Slotting(**item, drillDiameter=drillDiameter))

    def to_elem(self):
        cont = Element('Slottings')
        for s in self.items:
            cont.append(s.to_elem())
        return cont
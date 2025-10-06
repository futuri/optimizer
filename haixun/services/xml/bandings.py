from xml.etree.ElementTree import Element
from haixun.services.xml.banding import Banding

class Bandings:
    def __init__(self, back: float, right: float, front: float, left: float):
        # ( back, right, front, left )
        self.banding = Banding(back, right, front, left)

    def to_elem(self):
        cont = Element('Bandings')
        cont.append(self.banding.to_elem())
        return cont
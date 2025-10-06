from xml.etree.ElementTree import Element
from haixun.services.xml.slotting import Slotting

class Slottings:
    def __init__(self, raws: list[list] | None):
        # raws: [positionSide, (sx,sy), (ex,ey), (w,d), flag]
        self.items = []

        if raws is None:
            return

        if raws:
            for pos, start, end, size, flag in raws:
                self.items.append(
                    Slotting(pos, start, end, size, flag)
                )

    def to_elem(self):
        cont = Element('Slottings')
        for s in self.items:
            cont.append(s.to_elem())
        return cont
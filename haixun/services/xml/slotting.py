from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs
class Slotting:
    def __init__(self, positionSide: int,
                #slottingStartX: float, slottingStartY: float, slottingStartZ: float,
                start: tuple[float, float],
                #slottingEndX: float, slottingEndY: float, slottingEndZ: float,
                end: tuple[float, float],
                #slottingWidth: float, slottingDepth: float,
                size: tuple[float, float],
                slottingFlag: int):

        slottingStartX, slottingStartY  = start
        slottingStartZ = 0
        slottingEndX, slottingEndY = end
        slottingEndZ = 0
        slottingWidth, slottingDepth = size

        self.attrs = _filter_attrs({
            'positionSide': positionSide, # indica en que cara de la pieza se hace la ranura 0 inferior, 1 superior

            'slottingStartX': slottingStartX, # cabezal X inicio de la ranura
            'slottingStartY': slottingStartY, # cabezal Y inicio de la ranura
            'slottingStartZ': slottingStartZ, # broca a Z

            'slottingEndX': slottingEndX, # cabezal X final de la ranura
            'slottingEndY': slottingEndY, # cabezal Y final de la ranura
            'slottingEndZ': slottingEndZ, # broca a Z final de la ranura

            'slottingWidth': slottingWidth, # ancho de la ranura
            'slottingDepth': slottingDepth, # profundidad de la ranura

            'slottingFlag': slottingFlag, # 0: ranura, 1: agujero, 2: ranura con agujero
        })
    def to_elem(self):
        return Element('Slotting', self.attrs)
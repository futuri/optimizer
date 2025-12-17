from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs
class Slotting:
    def __init__(
        self,
        positionSide,
        slottingStartX,
        slottingStartY,
        slottingStartZ,
        slottingEndX,
        slottingEndY,
        slottingEndZ,
        slottingWidth,
        slottingDepth,
        slottingFlag,
        drillDiameter=6,
        **_ignored
    ):
        self.attrs = _filter_attrs({
            'positionSide': positionSide,
            'slottingStartX': slottingStartX + 4,
            'slottingStartY': slottingStartY - 4,
            'slottingStartZ': slottingStartZ,
            'slottingEndX': slottingEndX + 4,
            'slottingEndY': slottingEndY - 4,
            'slottingEndZ': slottingEndZ,
            'slottingWidth': slottingWidth,
            'slottingDepth': slottingDepth,
            'slottingFlag': slottingFlag,
        })
    def to_elem(self):
        return Element('Slotting', self.attrs)
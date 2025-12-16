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
            'slottingStartX': slottingStartX + (drillDiameter / 2),
            'slottingStartY': slottingStartY,
            'slottingStartZ': slottingStartZ,
            'slottingEndX': slottingEndX,# + (drillDiameter / 2),
            'slottingEndY': slottingEndY,
            'slottingEndZ': slottingEndZ,
            'slottingWidth': slottingWidth,
            'slottingDepth': slottingDepth,
            'slottingFlag': slottingFlag,
        })
    def to_elem(self):
        return Element('Slotting', self.attrs)
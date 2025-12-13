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
            'slottingStartX': slottingStartX,# + (drillDiameter / 2),
            'slottingStartY': slottingStartY,# - (drillDiameter / 2),
            'slottingStartZ': slottingStartZ,
            'slottingEndX': slottingEndX,
            'slottingEndY': slottingEndY,
            'slottingEndZ': slottingEndZ,
            'slottingWidth': slottingWidth,
            'slottingDepth': slottingDepth,
            'slottingFlag': slottingFlag,
        })
    def to_elem(self):
        return Element('Slotting', self.attrs)
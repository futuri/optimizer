from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs

class Point:
    def __init__(
        self,
        startPoint: str,
        endPoint: str,
        center: str = "(0,0,0)",
        radius: str = "0",
        arcDirection: str = "0",
        millingIndex: str = "0",
        cutHeight: str = "18",
        isLagestEdge: str = "1",
        cutPositionSide: str = "正面",
    ):
        self.attrs = _filter_attrs({
            "startPoint": startPoint,
            "endPoint": endPoint,
            "center": center,
            "radius": radius,
            "arcDirection": arcDirection,
            "millingIndex": millingIndex,
            "cutHeight": cutHeight,
            "isLagestEdge": isLagestEdge,
            "cutPositionSide": cutPositionSide,
        })

    def to_elem(self):
        return Element("Point", self.attrs)
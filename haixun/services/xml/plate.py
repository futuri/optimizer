from xml.etree.ElementTree import Element, SubElement
from haixun.helpers.clean import _filter_attrs
from haixun.services.xml.yxjslottings import YXJSlottings
from haixun.services.xml.h_slottings import H_Slottings
from haixun.services.xml.lmn_slottings import LMN_Slottings
from haixun.services.xml.grooves import Grooves

class Plate:
    def __init__(self, plateNumber: int, CabinetName: str, plateNickName: str = "",
                 width: float = 0, depth: float = 0, height: float = 0, plateFlag: int = 0,
                 materialName: str = "", materialColor: str = "", texTureName: str = "",
                 mapsType: str = "", quantity: int = 0, bandings=None, holes=None, points=None, slottings=None):
        self.attrs = _filter_attrs({
            'plateNumber': plateNumber, 'CabinetName': CabinetName,
            'plateNickName': plateNickName, 'width': width,
            'depth': depth, 'height': height, 'plateFlag': plateFlag,
            'materialName': materialName, 'materialColor': materialColor,
            'texTureName': texTureName, 'mapsType': mapsType, 'quantity': quantity,
        })
        self.bandings = bandings or []
        self.holes = holes or []
        self.points = points or []
        self.slottings = slottings or []

    def to_elem(self):
        p = Element('Plate', self.attrs)

        # Bandings
        p.append(self.bandings.to_elem())

        # Holes
        p.append(self.holes.to_elem())

        # Points
        p.append(self.points.to_elem())

        # Slottings
        p.append(self.slottings.to_elem())

        # Empty sections
        p.append(YXJSlottings().to_elem())
        p.append(H_Slottings().to_elem())
        p.append(LMN_Slottings().to_elem())
        p.append(Grooves().to_elem())
        return p
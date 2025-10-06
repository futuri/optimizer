from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs

class Plates:
    def __init__(self, mapsName: str = "", mapsType: str = "", plate_Remarks: str = "", plates=None):
        self.attrs = _filter_attrs({
            'mapsName': mapsName, 'mapsType': mapsType, 'plate_Remarks': plate_Remarks,
        })
        self.plates = plates or []

    def to_elem(self):
        cont = Element('Plates', self.attrs)
        for pl in self.plates:
            cont.append(pl.to_elem())
        return cont
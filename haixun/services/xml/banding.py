from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs


class Banding:
    def __init__(self, back: float, right: float, front: float, left: float):
        self.attrs = _filter_attrs({
            'bandingBack': back,
            'bandingRight': right,
            'bandingFront': front,
            'bandingLeft': left,
        })

    def to_elem(self):
        return Element('Banding', self.attrs)
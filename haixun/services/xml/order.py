from xml.etree.ElementTree import Element
from haixun.helpers.clean import _filter_attrs
from haixun.services.xml.plates import Plates

class Order:
    def __init__(self, orderID: int, productNumber: int,
                 orderName: str = "", dealerName: str = "",
                 createName: str = "", dealerAddress: str = "",
                 dealerPhone: str = "", orderMakeDate: str = "",
                 targetDeliveryDate: str = "", customerName: str = "",
                 customerCompany: str = "", customerPhone: str = "",
                 customerAddress: str = "", plates: Plates = None):
        self.attrs = _filter_attrs({
            'orderID': orderID,
            'orderName': orderName,
            'productNumber': productNumber,
            'dealerName': dealerName,
            'createName': createName,
            'dealerAddress': dealerAddress,
            'dealerPhone': dealerPhone,
            'orderMakeDate': orderMakeDate,
            'targetDeliveryDate': targetDeliveryDate,
            'customerName': customerName,
            'customerCompany': customerCompany,
            'customerPhone': customerPhone,
            'customerAddress': customerAddress,
        })
        self.plates = plates

    def to_elem(self):
        o = Element('Order', self.attrs)
        if self.plates:
            o.append(self.plates.to_elem())
        return o
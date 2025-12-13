from xml.etree.ElementTree import ElementTree, tostring
from haixun.services.xml.bandings import Bandings
from haixun.services.xml.order import Order
from haixun.services.xml.plate import Plate
from haixun.services.xml.plates import Plates
from haixun.services.xml.points import Points
from haixun.services.xml.holes import Holes
from haixun.services.xml.slottings import Slottings
from optimization.models.config import Config as ConfigModel

class XMLGenerator:
    def __init__(self, order: Order):
        self.order = order

    def generate(self) -> bytes:
        tree = ElementTree(self.order.to_elem())
        return tostring(tree.getroot(), encoding='utf-8', xml_declaration=True)

    @staticmethod
    def build(attrs: dict, lines: list[list], config: ConfigModel) -> bytes:
        plates: list[Plate] = []
        counter = 0
        for idx, line in enumerate(lines):
            material, qty, size, mapsType, bandings, plateNickName, points, holes, slottings = line
            idm, name, height = material

            # Parece que el optimizador entrega las etiquetas en modo espejo,
            # lo que sucede es que bf, bb, bl, br = bandings , donde left y right parece ser correcto
            # pero lo vamos a invertir para que no sea modo espejo
            bf, bb, br, bl = bandings

            #bandingBack="0.4" bandingRight="3" bandingFront="0" bandingLeft="0"

            # Hay una situacion con haixun, el xml se crea correctamente con width y su medida como tal de forma correcta
            # al igual que depth, pero al leerlo e interpretarlo, lo lee al reves (cuando carga en el software)
            # 👇 por eso aqui lo invertimos
            width, depth = size

            #print("\n\n")
            #print(f"Bandings: {bandings}")
            #print(f"Width: {width} - Depth: {depth}")
            #print(f"Banding Back: {bb} - Banding Right: {br} - Banding Front: {bf} - Banding Left: {bl}")

            w = width + br + bl
            d = depth + bb + bf

            #print(f"Width: {w} - Depth: {d}")
            #print("\n\n")

            plates.append(
                Plate(
                    plateNumber=f"{counter:03}",
                    CabinetName=name[:40],  # nombre del tablero
                    plateNickName=plateNickName[:50],  # descripcion del tablero
                    width=round(w, 1),
                    depth=round(d, 1),
                    materialName="",
                    materialColor=idm,
                    height=height,
                    mapsType=mapsType,
                    quantity=int(qty),
                    bandings=Bandings(bb, br, bf, bl),
                    slottings=Slottings(slottings, config.drill_diameter),
                    holes=Holes(holes),
                    points=Points(points),
                )
            )
            counter += 1

        obj = Plates(
            plate_Remarks=attrs.get('orderName','')[:50],
            plates=plates
        )
        order = Order(**attrs, plates=obj)
        return XMLGenerator(order).generate()

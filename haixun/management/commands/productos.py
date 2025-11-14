from django.core.management.base import BaseCommand
from haixun.models.baropt import Originmat as OriginmatModel
from haixun.models.baropt import Remainmat as RemainmatModel
from sale.models.bdferreteria import Producto as ProductoModel

class Command(BaseCommand):
    help = 'Prueba guardar base de datos'

    TABLEROS_ID = 26
    TAPACANTOS_ID = 2

    def handle(self, *args, **kwargs):
        productos = ProductoModel.objects.using('ferretero').filter(idcategoria=self.TABLEROS_ID, web=True).all()
        
        OriginmatModel.objects.using('baropt').all().delete()
        #RemainmatModel.objects.using('baropt').all().delete()

        for producto in productos:
            print("Producto: ", producto.id, producto.descripcion, producto.largo, producto.ancho, producto.espesor)
            espesor = producto.espesor
            if producto.espesor is None or producto.espesor == 0:
                espesor = 15

            #agregar
            OriginmatModel.objects.using('baropt').create(
                id=producto.id,
                originmatcode=producto.descripcion.strip()[:40],
                originmatname=producto.id,
                length=producto.largo if producto.largo else 0,
                width=producto.ancho if producto.ancho else 0,
                thickness=espesor,
                stocknumber=9999,
                color=producto.id,
                remark=producto.idmarca[:20],
                isoftenuse=True,
                cateid=1
            )
            """
            RemainmatModel.objects.using('baropt').create(
                id=producto.id,
                originid=producto.id,
                originname=producto.descripcion.strip(),
                length=producto.largo,
                width=producto.ancho,
                thickness=producto.espesor,
                stocknumber=9999,
                color=producto.id,
                remark=producto.idmarca
            )
            """

        self.stdout.write(self.style.SUCCESS('Check!'))
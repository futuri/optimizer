from django.core.management.base import BaseCommand
from django.utils.text import slugify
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
            
            espesor = producto.espesor
            if producto.espesor is None or producto.espesor == 0:
                espesor = 15

            #agregar
            try:
                color = slugify(producto.clave).lower() if producto.clave and len(producto.clave) >= 2 else producto.id
                OriginmatModel.objects.using('baropt').create(
                    id=producto.id,
                    originmatcode=producto.descripcion.strip()[:40],
                    originmatname=producto.id,
                    length=producto.largo if producto.largo else 0,
                    width=producto.ancho if producto.ancho else 0,
                    thickness=espesor,
                    stocknumber=1000,
                    color=color,
                    remark=producto.idmarca,
                    isoftenuse=True,
                    cateid=1
                )
                print(f"✓ Producto {producto.id} ({producto.descripcion}) - C:{color} L:{producto.largo}, A:{producto.ancho}, E:{producto.espesor}")
            except Exception as e:
                print(f"✗ Producto {producto.id} ({producto.descripcion}) - Error: {str(e)}")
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
from django.core.management.base import BaseCommand
import pyodbc
from haixun.models.batch import Batch as BatchModel
from datetime import datetime
from haixun.models.pmproduceinfo import Pmproduceinfo as PmproduceinfoModel

class Command(BaseCommand):
    help = 'Prueba guardar base de datos'

    def handle(self, *args, **kwargs):
        """
        cnxn = pyodbc.connect(
            r"Driver={Microsoft Access Driver (*.mdb, *.accdb)};"
            r"DBQ=C:\core\.bin\HaiXun\Batch.mdb;"
            r"Uid=admin;Pwd=;"
        )
        cursor = cnxn.cursor()
        cursor.execute("SELECT * FROM Batch")
        for id in cursor.fetchall():
            print(f"{id}")
        """
      # prepara services fuera del loop
        services_variants = [
            ('corteespeciald', 'CORTEESPECIALD'),
            ('corteespecialg', 'CORTEESPECIALG'),
            ('c45jaladord', 'C45JALADORD'),
            ('c45jalador', 'C45JALADOR'),
            ('huecobisagra', 'HUECO BISAGRA'),
            ('huecobisagra', 'HUECOBISAGRA'),
            ('corteespecial', 'CORTE ESPECIAL'),
            ('corteespecial', 'CORTEESPECIAL'),
            ('engrosado', 'ENGROSADO'),
            ('corte45', 'CORTE 45'),
            ('c45union', 'C45UNION'),
            ('corte45', 'CORTE45'),
            ('cantod', 'CANTOD'),
            ('cantog', 'CANTOG'),
            ('canal', 'RANURA'),
            ('canal', 'CANAL')
        ]

        servicios = {}
        pmproduceinfo = PmproduceinfoModel.objects.using('batch')\
            .filter(batchid=20).exclude(name__exact='').all()

        for pmprodinfo in pmproduceinfo:
            color = pmprodinfo.color
            name = (pmprodinfo.name or "").upper()

            if color not in servicios:
                servicios[color] = {}

            # Crear una copia del nombre para ir marcando las coincidencias encontradas
            remaining_name = name
            used_services = set()

            for key, service_variant in services_variants:
                if key not in used_services and service_variant in remaining_name:
                    # Contar cuántas veces aparece esta variante
                    count = remaining_name.count(service_variant)
                    if count > 0:
                        servicios[color].setdefault(key, 0)
                        servicios[color][key] += count
                        # Marcar como usado para evitar duplicados
                        used_services.add(key)
                        # Remover todas las ocurrencias de esta variante
                        remaining_name = remaining_name.replace(service_variant, '')

        print(servicios)


        print("---------------- > ")
        #print("Prueba de guardado")
        #batch = BatchModel.objects.using('batch').create(
        #    batchname='una ultima prueba de esto para empezar lo de savec realmente',
        #    batchsavetime=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        #    batchremark='una ultima prueba de esto para empezar lo de savec realmente',
        #    accountid='admin'
        #)
        #print(batch)
        #return False


        batch = BatchModel.objects.using('batch').filter(accountid='admin').first()

        print(batch)

        print("----------------")

        self.stdout.write(self.style.SUCCESS('Check!'))
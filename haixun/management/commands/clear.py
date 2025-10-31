from django.core.management.base import BaseCommand
from haixun.models.batch import Batch as BatchModel
from haixun.models.batch import Convertoutrecs as ConvertoutrecsModel
from haixun.models.batch import Inputominfo as InputominfoModel
from haixun.models.batch import Inputpminfo as InputpminfoModel
from haixun.models.batch import Optsolution as OptSolutionModel
from haixun.models.batch import Optsolutionstatics as OptsolutionstaticsModel
from haixun.models.batch import Orderinfo as OrderinfoModel
from haixun.models.batch import Outrecs as OutrecsModel
from haixun.models.batch import Plateinfo as PlateinfoModel
from haixun.models.batch import Pmproduceinfo as PmproduceinfoModel
from haixun.models.batch import Pmproduceinfoyx as PmproduceinfoyxModel
from haixun.models.batch import Staticomgcodedxf as StaticomgcodedxfModel

class Command(BaseCommand):
    help = '-> Eliminar batch de Haixun por project_id'


    def handle(self, *args, **kwargs):
        project_id = "001"
        # Obtengo el id
        batch = BatchModel.objects.using('batch').filter(batchremark=f"OPT{project_id}").first()


        if batch:
            ConvertoutrecsModel.objects.using('batch').filter(batchid=batch.id).delete()
            InputominfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            InputpminfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            OptSolutionModel.objects.using('batch').filter(batchid=batch.id).delete()
            OptsolutionstaticsModel.objects.using('batch').filter(batchid=batch.id).delete()
            OrderinfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            OutrecsModel.objects.using('batch').filter(batchid=batch.id).delete()
            PlateinfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            PmproduceinfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            PmproduceinfoyxModel.objects.using('batch').filter(batchid=batch.id).delete()
            StaticomgcodedxfModel.objects.using('batch').filter(batchid=batch.id).delete()
            BatchModel.objects.using('batch').filter(id=batch.id).delete()


        
from django.core.management.base import BaseCommand
from baropt.utils.batch import BatchUtil
from baropt.models.batch import Batch as BaroptBatchModel
from baropt.models.batch import Outrecs as BaroptOutrecsModel
from baropt.models.batch import Optsolution as BaroptOptsolutionModel
from baropt.models.batch import Inputpminfo as BaroptInputpminfoModel
from baropt.models.batch import Pmproduceinfo as BaroptPmproduceinfoModel

class Command(BaseCommand):
    help = 'CLonar tablas de Haixun a Baropt'

    def handle(self, *args, **kwargs):
        project_id = "002"
        try:
            BatchUtil.clone(project_id)

            # CONSULTO DIRECTAMENTE LA BD
            print("---->")
            batch = BaroptBatchModel.objects.using('default').filter(batchremark=f"OPT{project_id}").first()
            print(batch)
            optsolution = BaroptOptsolutionModel.objects.using('default').filter(batchid=batch.id).all()
            print(optsolution)
            pmproduceinfo = BaroptPmproduceinfoModel.objects.using('default').filter(batchid=batch.id).exclude(name__exact='').all()
            print(pmproduceinfo)
            print("<----")

            BatchUtil.clean(project_id)

        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Error durante la clonación: {e}"))
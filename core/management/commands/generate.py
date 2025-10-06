from django.core.management.base import BaseCommand
from haixun.utils.edges import EdgesUtil
from optimization.models.optimization import Optimization as OptimizationModel

class Command(BaseCommand):
    help = 'Generar PDF'

    def handle(self, *args, **kwargs):

        optimization = OptimizationModel.objects.filter(project=26).first()
        files = EdgesUtil.pdf(optimization=optimization)
        
        self.stdout.write(self.style.SUCCESS('Check!'))
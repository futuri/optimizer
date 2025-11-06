from django.contrib import admin
from baropt.models.batch import Batch as BaroptBatchModel
from baropt.models.batch import Outrecs as BaroptOutrecsModel
from baropt.models.batch import Optsolution as BaroptOptsolutionModel
from baropt.models.batch import Inputpminfo as BaroptInputpminfoModel
from baropt.models.batch import Pmproduceinfo as BaroptPmproduceinfoModel

@admin.register(BaroptBatchModel)
class BatchAdmin(admin.ModelAdmin):
    pass

@admin.register(BaroptOutrecsModel)
class OutrecsAdmin(admin.ModelAdmin): 
    pass

@admin.register(BaroptOptsolutionModel)
class OptsolutionAdmin(admin.ModelAdmin):
    pass

@admin.register(BaroptInputpminfoModel)
class InputpminfoAdmin(admin.ModelAdmin):
    pass

@admin.register(BaroptPmproduceinfoModel)
class PmproduceinfoAdmin(admin.ModelAdmin):
    pass
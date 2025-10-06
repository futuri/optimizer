from django.db import models

class TUnidadMedidaModel(models.Model):
    nro = models.CharField(max_length=4, blank=True, null=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tunidad_medida'

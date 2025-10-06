from django.conf import settings
from django.db import models
from rest_framework import serializers
from django.db.models import Q
from django.db import models
from product.models.producto import ProductoModel
from django.utils.text import slugify
from project.models.project_association import ProjectAssociationModel, ProjectAssociationSerializer

class VentaDetalleModel(models.Model):
    idventa = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    valoru = models.DecimalField(max_digits=16, decimal_places=6, blank=True, null=True)
    tprecio = models.CharField(max_length=3, blank=True, null=True)
    preciou = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tafectacion = models.IntegerField(blank=True, null=True)
    codigo_dscto = models.CharField(max_length=3, blank=True, null=True)
    descripcion_dscto = models.CharField(max_length=50, blank=True, null=True)
    factor_dscto = models.FloatField(blank=True, null=True)
    monto_dscto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    base_dscto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    igv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    clote = models.CharField(max_length=20, blank=True, null=True)
    fvencimiento = models.CharField(max_length=50, blank=True, null=True)

    @property
    def url(self):
        if self.descripcion:
            handle = slugify(self.descripcion)
            return '/products/' + handle + '-' + str(self.idproducto)
        return str(self.id)

    @property
    def imagenes(self):
        if self.idproducto:
            return ProductoModel.objects.get(id=self.idproducto).imagenes
        return None

    @property
    def proyecto(self):
        project_association = ProjectAssociationModel.objects.filter(index=self.id, table="venta_detalle").first()
        if project_association:
            return project_association.project.id
        return None

    class Meta:
        managed = False
        db_table = 'venta_detalle'

class VentaDetalleSerializer(serializers.ModelSerializer):
    url = serializers.CharField()
    imagenes = serializers.ListField(child = serializers.DictField(child = serializers.CharField()))
    proyecto = serializers.IntegerField()
    #proyecto = ProjectAssociationSerializer()

    def to_representation(self, obj):
        #self.fields['preciou'] = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=False)
        self.fields['cantidad'] = serializers.IntegerField()
        return super().to_representation(obj)

    class Meta:
        model = VentaDetalleModel
        fields = '__all__'
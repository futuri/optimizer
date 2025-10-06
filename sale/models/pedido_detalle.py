from django.db import models
from rest_framework import serializers
from django.utils.text import slugify
from product.models.tunidad_medida import TUnidadMedidaModel

class PedidoDetalleModel(models.Model):
    idpedido = models.IntegerField(blank=True, null=True)
    idestablecimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    factor = models.IntegerField(blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    dscto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)

    @property
    def imagenes(self):
        if self.idproducto:
            from product.models.producto import ProductoModel
            return ProductoModel.objects.get(id=self.idproducto).imagenes
        return None

    @property
    def idcategoria(self):
        if self.idproducto:
            from product.models.producto import ProductoModel
            return ProductoModel.objects.get(id=self.idproducto).idcategoria
        return None

    @property
    def medida(self):
        if self.unidad:
            tipo_unidad_medida = TUnidadMedidaModel.objects.filter(estado=1, nro=self.unidad).values('descripcion').first()['descripcion']
            if tipo_unidad_medida:
                return tipo_unidad_medida
        return None

    @property
    def url(self):
        handle = slugify(self.descripcion)
        return '/products/' + handle + '-' + str(self.idproducto)

    class Meta:
        managed = False
        db_table = 'pedido_detalle'

class PedidoDetalleSerializer(serializers.ModelSerializer):
    url = serializers.CharField()
    medida = serializers.CharField()
    imagenes = serializers.ListField(child = serializers.DictField(child = serializers.CharField()))
    idcategoria = serializers.IntegerField()

    class Meta:
        model = PedidoDetalleModel
        fields = '__all__'
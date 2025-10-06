from django.db import models
from rest_framework import serializers
import os
from shop.models.theme import ThemeModel, ThemeSerializer
from collection.models.categoria import CategoriaModel, CategoriaSerializer
from shop.models.metafield import MetafieldModel

class EmpresaManager(models.Manager):

    def retrieve(self, **filter):
        empresa = EmpresaModel.objects.filter(**filter).first()
        serializer = EmpresaSerializer(instance=empresa)

        return serializer.data

class EmpresaModel(models.Model):
    codigo = models.CharField(max_length=4, blank=True, null=True)
    ruc = models.CharField(max_length=12, blank=True, null=True)
    empresa = models.CharField(max_length=200, blank=True, null=True)
    ncomercial = models.CharField(max_length=100, blank=True, null=True)
    producto = models.IntegerField(blank=True, null=True)
    dscto = models.IntegerField(blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    igv = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    isc = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    icbper = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    logo = models.CharField(max_length=100, blank=True, null=True)
    lticket = models.CharField(max_length=100, blank=True, null=True)
    pie = models.TextField(blank=True, null=True)
    time = models.IntegerField(blank=True, null=True)
    pestablecimiento = models.IntegerField(blank=True, null=True)
    token_api = models.CharField(max_length=150, blank=True, null=True)
    ruta_api = models.CharField(max_length=150, blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    envio_automatico = models.IntegerField(blank=True, null=True)
    envio_boleta = models.IntegerField(blank=True, null=True)
    envio_guia = models.IntegerField(blank=True, null=True)
    usuario_soap = models.CharField(max_length=20, blank=True, null=True)
    clave_soap = models.CharField(max_length=20, blank=True, null=True)
    certificado = models.CharField(max_length=50, blank=True, null=True)
    certificado_clave = models.CharField(max_length=50, blank=True, null=True)
    certificado_vence = models.DateField(blank=True, null=True)
    edicion = models.IntegerField(blank=True, null=True)
    id_validador = models.CharField(max_length=200, blank=True, null=True)
    secret_validador = models.CharField(max_length=200, blank=True, null=True)
    token_validador = models.TextField(blank=True, null=True)
    fecha_validador = models.DateTimeField(blank=True, null=True)
    expires_validador = models.IntegerField(blank=True, null=True)
    id_gre = models.CharField(max_length=200, blank=True, null=True)
    secret_gre = models.CharField(max_length=200, blank=True, null=True)
    token_gre = models.TextField(blank=True, null=True)
    fecha_gre = models.DateTimeField(blank=True, null=True)
    expires_gre = models.IntegerField(blank=True, null=True)
    sucursales = models.IntegerField(blank=True, null=True)

    objects = EmpresaManager()

    @property
    def domain(self):
        return 'savec.pe'

    @property
    def theme(self):
        return ThemeModel.objects.filter(role='main').first()

    @property
    def linklists(self):
        return CategoriaModel.objects.all()

    @property
    def config(self):
        sorteo = MetafieldModel.objects.filter(type='sorteo').first()

        config = {
            "description": "",
            "money_format": "S/%.2f",
            "money_with_currency_format": "S/%.2f PEN",
            "currency": "PEN",
            "metafield": {
                "social_networks": [],
                "sorteo": int(sorteo.value) if sorteo else None
            }
        }
        return config

    class Meta:
        managed = False
        db_table = 'empresa'

class EmpresaSerializer(serializers.ModelSerializer):
    config = serializers.DictField(child = serializers.JSONField())
    theme = ThemeSerializer(many=False, read_only=True)
    domain = serializers.CharField()
    linklists = CategoriaSerializer(many=True, read_only=True)

    class Meta:
        model = EmpresaModel
        fields = ('id', 'domain', 'config', 'theme', 'codigo', 'ruc', 'empresa', 'ncomercial', 'producto', 'dscto', 'tcambio', 'igv', 'isc', 'icbper', 'logo', 'lticket', 'pie', 'time', 'pestablecimiento', 'token_api', 'ruta_api', 'tipo_soap', 'envio_automatico', 'envio_boleta', 'envio_guia', 'usuario_soap', 'clave_soap', 'certificado', 'certificado_clave', 'certificado_vence', 'edicion', 'id_validador', 'secret_validador', 'token_validador', 'fecha_validador', 'expires_validador', 'id_gre', 'secret_gre', 'token_gre', 'fecha_gre', 'expires_gre', 'sucursales', 'linklists')


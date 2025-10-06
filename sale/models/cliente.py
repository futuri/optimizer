from django.db import models
from rest_framework import serializers

class ClienteManager(models.Manager):
    def retrieve(self, cliente_id):
        cliente = ClienteModel.objects.filter(id=cliente_id).get()
        serializer = ClienteSerializer(instance=cliente, many=False)
        return serializer.data

class ClienteModel(models.Model):
    tdocumento = models.CharField(max_length=3, blank=True, null=True)
    nombres = models.CharField(max_length=200, blank=True, null=True)
    documento = models.CharField(max_length=15, blank=True, null=True)
    pais = models.CharField(max_length=5, blank=True, null=True)
    departamento = models.CharField(max_length=3, blank=True, null=True)
    provincia = models.CharField(max_length=5, blank=True, null=True)
    distrito = models.CharField(max_length=8, blank=True, null=True)
    direccion = models.CharField(max_length=100, blank=True, null=True)
    telefono = models.CharField(max_length=50, blank=True, null=True)
    email = models.CharField(max_length=50, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)
    objects = ClienteManager()

    class Meta:
        managed = False
        db_table = 'cliente'

class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClienteModel
        fields = '__all__'
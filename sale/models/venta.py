from django.conf import settings
from django.db import models
from rest_framework import serializers
from django.db.models import Q
import jwt
from customer.models.customer import CustomerModel
from customer.models.customer_document import CustomerDocumentModel
from customer.models.cliente import ClienteModel
from order.models.venta_detalle import VentaDetalleModel, VentaDetalleSerializer
from itertools import chain

class VentaManager(models.Manager):
    SORT_BY = {
        "created-descending": {"key": "femision", "reverse": True},
        "created-ascending": {"key": "femision", "reverse": False},
        "price-descending": {"key": "importe", "reverse": True},
        "price-ascending": {"key": "importe", "reverse": False},
        "company-descending": {"key": "cliente", "reverse": True},
        "company-ascending": {"key": "cliente", "reverse": False}
    }

    def ventas(self, customer_id, initial_date, final_date, document, project, sort_by="created-descending"):
        if not customer_id:
            return {}

        #aqui filtro el documento del cliente
        if document != "":
            customer_document = [CustomerDocumentModel.objects.filter(customer_id=customer_id, number=document).first()]
        else:
            customer_document = CustomerDocumentModel.objects.filter(customer_id=customer_id).all()

        lista = []

        if not self.SORT_BY[sort_by]:
            sort_by = "created-descending"

        #toda este procedimiento se tiene que ejecutar al comprobar que el customer, realmente le pertenece
        #la asociacion del customer.index, customer.phone, y documentos
        if customer_document:
            for document in customer_document:
                if document and document.number:
                    clientes = ClienteModel.objects.filter(documento=document.number).all()
                    for cliente in clientes:
                        compras = VentaModel.objects.filter(idcliente=cliente.id, femision__range=[initial_date, final_date]).all()
                        serializer = VentaSerializer(instance=compras, many=True)
                        for compra in serializer.data:
                            if compra not in lista:
                                if project != "" and compra['detalles']:
                                    for detalle in compra['detalles']:
                                        if detalle['proyecto'] == int(project):
                                            lista.append(compra)
                                            break
                                else:
                                    lista.append(compra)
            """
            if customer.index:
                compras = VentaModel.objects.filter(idcliente=customer.index).all()
                serializer = VentaSerializer(instance=compras, many=True)
                for compra in serializer.data:
                    if compra not in lista:
                        lista.append(compra)

            clientes = ClienteModel.objects.filter(telefono=customer.phone).all()
            for cliente in clientes:
                compras = VentaModel.objects.filter(idcliente=cliente.id).all()
                serializer = VentaSerializer(instance=compras, many=True)
                for compra in serializer.data:
                    if compra not in lista:
                        lista.append(compra)
            """

            # ordernar
            lista.sort(key=lambda x: x[self.SORT_BY[sort_by]['key']], reverse=self.SORT_BY[sort_by]['reverse'])

            return lista

        return {}

    def detalles(self, customer_id, initial_date, final_date, document, project, sort_by="created-descending"):
        if not customer_id:
            return {}

        if document != "":
            customer_document = [CustomerDocumentModel.objects.filter(customer_id=customer_id, number=document).first()]
        else:
            customer_document = CustomerDocumentModel.objects.filter(customer_id=customer_id).all()

        lista = []

        if not self.SORT_BY[sort_by]:
            sort_by = "created-descending"

        if customer_document:
            for document in customer_document:
                if document and document.number:
                    clientes = ClienteModel.objects.filter(documento=document.number).all()
                    for cliente in clientes:
                        compras = VentaModel.objects.filter(idcliente=cliente.id, femision__range=[initial_date, final_date]).all()
                        serializer = VentaSerializer(instance=compras, many=True)
                        for compra in serializer.data:
                            if compra not in lista:
                                if project != "" and compra['detalles']:
                                    for detalle in compra['detalles']:
                                        if detalle['proyecto'] == int(project):
                                            detalle['idcliente'] = compra['idcliente']
                                            detalle['cliente'] = compra['cliente']
                                            detalle['femision'] = compra['femision']
                                            detalle['documento'] = compra['documento']
                                            detalle['serie'] = compra['serie']
                                            detalle['numero'] = compra['numero']

                                            lista.append(detalle)
                                else:
                                    for detalle in compra['detalles']:
                                        detalle['idcliente'] = compra['idcliente']
                                        detalle['cliente'] = compra['cliente']
                                        detalle['femision'] = compra['femision']
                                        detalle['documento'] = compra['documento']
                                        detalle['serie'] = compra['serie']
                                        detalle['numero'] = compra['numero']

                                        lista.append(detalle)

            lista.sort(key=lambda x: x[self.SORT_BY[sort_by]['key']], reverse=self.SORT_BY[sort_by]['reverse'])

            return lista
        return {}

class VentaModel(models.Model):
    TIPO_COMPROBANTE = {
        '01': 'Factura',
        '03': 'Boleta de Venta',
        '07': 'Nota de Crédito',
        '08': 'Nota de Débito',
        '99': 'Nota de Venta',
        '09': 'Guía de Remisión Remitente'
    }

    nulo = models.IntegerField()
    iduser = models.IntegerField(blank=True, null=True)
    grupo = models.CharField(max_length=2, blank=True, null=True)
    tcomprobante = models.CharField(max_length=3, blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)
    toperacion = models.CharField(max_length=5, blank=True, null=True)
    moneda = models.CharField(max_length=3, blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    hemision = models.TimeField(blank=True, null=True)
    fvencimiento = models.DateField(blank=True, null=True)
    tdscto = models.FloatField(blank=True, null=True)
    tcargo = models.FloatField(blank=True, null=True)
    tgravado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tinafecto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    texonerado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tigv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    izipay = models.FloatField(blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    cuotas = models.IntegerField(blank=True, null=True)
    mcuota = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pcuota = models.CharField(max_length=20, blank=True, null=True)
    fpago = models.DateField(blank=True, null=True)
    lote = models.IntegerField(blank=True, null=True)
    proyecto = models.CharField(max_length=100, blank=True, null=True)
    filename = models.CharField(max_length=50, blank=True, null=True)
    hash = models.CharField(max_length=255, blank=True, null=True)
    has_xml = models.IntegerField(blank=True, null=True)
    has_pdf = models.IntegerField(blank=True, null=True)
    has_cdr = models.IntegerField(blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    tipo_estado = models.CharField(max_length=2, blank=True, null=True)
    respuesta_sunat = models.TextField(blank=True, null=True)
    rectificar = models.IntegerField()
    respuesta_rectificar = models.TextField(blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)
    objects = VentaManager()

    @property
    def detalles(self):
        detalles = VentaDetalleModel.objects.filter(idventa=self.id).all()
        return detalles

    @property
    def documento(self):
        if self.idcliente:
            return ClienteModel.objects.get(id=self.idcliente).documento
        return None

    class Meta:
        managed = False
        db_table = 'venta'

class VentaSerializer(serializers.ModelSerializer):
    detalles = VentaDetalleSerializer(many=True, read_only=True)
    documento = serializers.CharField()

    class Meta:
        model = VentaModel
        fields = '__all__'

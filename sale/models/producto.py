from django.db import models
from rest_framework import serializers
from django.utils.text import slugify
from django.db.models import Q
from shop.models.empresa import EmpresaModel, EmpresaSerializer
from product.models.marca import MarcaModel
from product.models.tunidad_medida import TUnidadMedidaModel
from collection.models.subcategoria import SubcategoriaModel
import json
from api.utils import pluralize

#class ProductoLookup(models.Lookup):
#   lookup_name = 'search'
#
#   def as_mysql(self, compiler, connection):
#       lhs, lhs_params = self.process_lhs(compiler, connection)
#       rhs, rhs_params = self.process_rhs(compiler, connection)
#       params = lhs_params + rhs_params
#       return 'MATCH (%s) AGAINST (%s IN BOOLEAN MODE)' % (lhs, rhs), params

class ProductoManager(models.Manager):

    def retrieve(self, **filter):
        producto = ProductoModel.objects.filter(**filter).filter(web=True).first()
        serializer = ProductoSerializer(instance=producto, many=False)
        return serializer.data

    def search(self, query):
        #productos = ProductoModel.objects.filter(web=True).filter(Q(descripcion__search=query) | Q(informacion__search=query) | Q(descripcion__icontains=query) | Q(informacion__icontains=query)).all()
        first_letter = query[0]
        string = f"SELECT * FROM producto WHERE web = 1 AND (MATCH (descripcion, informacion) AGAINST ('{query}' IN BOOLEAN MODE) OR descripcion LIKE '%%{query}%%' OR informacion LIKE '%%{query}%%') ORDER BY CASE WHEN descripcion LIKE '%%{first_letter}%%' THEN 1 ELSE 2 END"
        productos = ProductoModel.objects.raw(string)
        serializer = ProductoSerializer(instance=productos, many=True)
        return serializer.data

    def searchThickness(self, espesor=18):
        string = f"SELECT * FROM producto WHERE descripcion LIKE '%%2.15X2.44 {espesor}MM%%'"
        productos = ProductoModel.objects.raw(string)
        serializer = ProductoSerializer(instance=productos, many=True)
        return serializer.data


class ProductoModel(models.Model):
    tipo = models.CharField(max_length=1, blank=True, null=True)
    idcategoria = models.IntegerField(blank=True, null=True)
    idsubcategoria = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=250, blank=True, null=True)
    idmarca = models.IntegerField(blank=True, null=True)
    umedidav = models.CharField(max_length=4, blank=True, null=True)
    umedidac = models.CharField(max_length=4, blank=True, null=True)
    umedidab = models.CharField(max_length=4, blank=True, null=True)
    codbarra = models.CharField(max_length=20, blank=True, null=True)
    mstock = models.FloatField(blank=True, null=True)
    tafectacion = models.CharField(max_length=3, blank=True, null=True)
    moneda = models.CharField(max_length=3, blank=True, null=True)
    compra = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    venta = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    factor = models.IntegerField(blank=True, null=True)
    pcompra = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pventa = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    factorb = models.IntegerField(blank=True, null=True)
    pblister = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    lote = models.IntegerField()
    informacion = models.TextField(blank=True, null=True)
    ruta = models.TextField(blank=True, null=True)
    peso = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    codigo = models.CharField(max_length=20, blank=True, null=True)
    clave = models.CharField(max_length=20, blank=True, null=True)
    web = models.IntegerField(blank=True, null=True)
    desarrollador = models.TextField(blank=True, null=True)
    largo = models.IntegerField(blank=True, null=True)
    ancho = models.IntegerField(blank=True, null=True)
    espesor = models.IntegerField(blank=True, null=True)
    td1 = models.IntegerField(blank=True, null=True)
    td2 = models.IntegerField(blank=True, null=True)
    rotacion = models.IntegerField(blank=True, null=True)
    cuarto = models.IntegerField(blank=True, null=True)
    medio = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField()

    objects = ProductoManager()

    @property
    def url(self):
        if self.descripcion:
            handle = slugify(self.descripcion)
            return '/products/' + handle + '-' + str(self.id)
        return str(self.id)

    @property
    def precio(self):
        if self.moneda == "USD":
            tcambio = EmpresaModel.objects.filter(id=1).values('tcambio').first()['tcambio']
            return round(self.pventa * tcambio, 2)
        return self.pventa

    @property
    def precio_paquete(self):
        if self.moneda == "USD":
            tcambio = EmpresaModel.objects.filter(id=1).values('tcambio').first()['tcambio']
            return round(self.pblister * tcambio, 2)
        return self.pblister

    @property
    def imagenes(self):
        if self.ruta:
            data = []
            rutas = self.ruta.replace('http://sistema.savec.pe/', 'https://savec.pe/cdn/').split(',')

            for ruta in rutas:
                data.append({
                    'src': ruta,
                    'alt': self.descripcion
                })
            return data
        return []

    @property
    def marca(self):
        if self.idmarca:
            return MarcaModel.objects.filter(id=self.idmarca).values('nombre').first()['nombre']
        return None

    @property
    def titulo(self):
        if self.idmarca:
            return f'{self.descripcion} [{self.marca}]'
        return self.descripcion

    @property
    def subcategoria(self):
        if self.idsubcategoria:
            return SubcategoriaModel.objects.filter(id=self.idsubcategoria).values('descripcion').first()['descripcion']
        return None

    @property
    def stock(self):
        if self.mstock:
            return int(self.mstock)

    #@property
    #def metafield(self):
        #if self.desarrollador:
            #try:
                #return json.loads(self.desarrollador)
            #except Exception as e:
                #return {}
        #return {}

    @property
    def medida(self):
        data = {
            'umedidav': '',
            'p_umedidav': '',
            #'umedidac': '',
            'umedidab': '',
            'p_umedidab': '',
        }

        tipo_unidad_medida = TUnidadMedidaModel.objects.filter(estado=1).values('nro','descripcion').all()

        for unidad_medida in tipo_unidad_medida:
            if unidad_medida['nro'] == self.umedidav:
                data['umedidav'] = unidad_medida['descripcion']
                data['p_umedidav'] = pluralize(unidad_medida['descripcion'])
            #if unidad_medida['nro'] == self.umedidac:
                #data['umedidac'] = unidad_medida['descripcion']
            if unidad_medida['nro'] == self.umedidab:
                data['umedidab'] = unidad_medida['descripcion']
                data['p_umedidab'] = pluralize(unidad_medida['descripcion'])

        return data

    class Meta:
        managed = False
        db_table = 'producto'

class ProductoSerializer(serializers.ModelSerializer):
    url = serializers.CharField()
    precio = serializers.FloatField()
    precio_paquete = serializers.FloatField()
    imagenes = serializers.ListField(child = serializers.DictField(child = serializers.CharField()))
    marca = serializers.CharField()
    titulo = serializers.CharField()
    subcategoria = serializers.CharField()
    medida = serializers.DictField(child = serializers.CharField())
    stock = serializers.IntegerField()

    def to_representation(self, obj):
        try:
            obj.desarrollador = json.loads(obj.desarrollador)

            data = {
                'name': f"{obj.desarrollador['name']} [{obj.marca}]",
                'options': []
            }

            for key, value in obj.desarrollador.items():
                if key != 'name':
                    for opt_k, opt_v in value.items():
                        #print("NAME ----------->>>", opt_k)
                        for k, v in enumerate(opt_v):
                            #descripcion = ProductoModel.objects.filter(id=v['id']).values('descripcion').first()['descripcion']
                            #get descripcion and clave
                            producto = ProductoModel.objects.filter(id=v['id']).values('descripcion', 'clave').first()
                            handle = slugify(producto.get('descripcion'))
                            opt_v[k]['key'] = str(producto.get('clave'))
                            opt_v[k]['url'] = '/products/' + handle + '-' + str(v['id'])

                        data['options'].append({
                            'name': opt_k,
                            'values': opt_v
                        })

            obj.desarrollador = data
        except Exception as e:
            print(e)
            obj.desarrollador = {}

        self.fields['desarrollador'] = serializers.DictField(child = serializers.JSONField())

        return super().to_representation(obj)

    class Meta:
        model = ProductoModel
        fields = '__all__'
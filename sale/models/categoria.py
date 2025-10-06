from django.db import models
from rest_framework import serializers
from django.utils.text import slugify
from collection.models.subcategoria import SubcategoriaModel, SubcategoriaSerializer
from django.apps import apps
import product.models.producto as Producto
from django.db.models.functions import Coalesce
from cart.models.pedido_detalle import PedidoDetalleModel, PedidoDetalleSerializer
from collection.models.subcategoria import SubcategoriaModel, SubcategoriaSerializer
from django.db.models import Q, F, FloatField, IntegerField, ExpressionWrapper, Sum, DecimalField, Case, CharField, Value, When, Count

class CategoriaLookup(models.Lookup):
   lookup_name = 'search'

   def as_mysql(self, compiler, connection):
       lhs, lhs_params = self.process_lhs(compiler, connection)
       rhs, rhs_params = self.process_rhs(compiler, connection)
       params = lhs_params + rhs_params
       return 'MATCH (%s) AGAINST (%s IN BOOLEAN MODE)' % (lhs, rhs), params

class CategoriaManager(models.Manager):

    ALL = 'all'
    INDEX = 'index'

    def retrieve(self, handle, page, query, related=None):
        data = {}
        is_collection = False
        subcategoria_id = None

        if isinstance(handle, str):
            subcategoria_id = handle.split('-')[-1]

            if not subcategoria_id.isdigit():
                handle = handle.replace('-', ' ')
                is_collection = True

        if related is not None:
            categoria = CategoriaModel.objects.filter(id=related).first()
            data['nombre'] = categoria.nombre
            data['tipo'] = "categoria"
            productos = Producto.ProductoModel.objects.filter(web=True, idcategoria=categoria.id).all().order_by('?')[0:8]
            serializer = Producto.ProductoSerializer(instance=productos, many=True)
            data['productos'] = serializer.data
        elif handle == self.ALL:
            data['nombre'] = 'Todos los productos'
            productos = Producto.ProductoModel.objects.filter(web=True).all()
            serializer = Producto.ProductoSerializer(instance=productos, many=True)
            data['productos'] = serializer.data
        elif page == self.INDEX:
            #excludes = ['SERVICIO', 'BARRA DE CONSTRUCCION', 'INSTALACIÓN']
            """
            first_three_tm = PedidoDetalleModel.objects.annotate(
                is_t_melamina=Case(
                    When(descripcion__istartswith='T. MELAMINA', then=Value(1)),
                    default=Value(0),
                    output_field=IntegerField()
                ),
                #total_vendido=Coalesce(Sum(ExpressionWrapper(F('cantidad'), output_field=IntegerField())), 0)
                cantidad_registros=Count('idproducto')
            ).order_by('-is_t_melamina')[:4]

            PedidoDetalleModel.objects.extra(
                where=["tu_campo = %s"],
                params=[valor_campo]
            )
            """

            other_products = PedidoDetalleModel.objects.exclude(
                Q(descripcion__icontains='SERVICIO') |
                Q(descripcion__icontains='BARRA DE CONSTRUCCION') |
                Q(descripcion__icontains='TAPACANTO') |
                Q(descripcion__icontains='BACKER') |
                Q(descripcion__icontains='TORNILLOS') |
                Q(descripcion__icontains='CEMENTO') |
                Q(descripcion__icontains='RANURADO') |
                Q(descripcion__icontains='CORTE') |
                Q(descripcion__icontains='INSTALACIÓN')
                #Q(descripcion__icontains='T. MELAMINA')
            ).annotate(
                total_vendido=Coalesce(Sum(ExpressionWrapper(F('cantidad'), output_field=IntegerField())), 0)
            ).order_by('-total_vendido')[:20]

            best_sellers = other_products

            serializer = PedidoDetalleSerializer(instance=best_sellers, many=True)
            data['best_sellers'] = [serializer.data]

            categories = SubcategoriaModel.objects.filter(idcategoria=26).annotate(
                starts_with_p=Case(
                    When(descripcion__istartswith='P', then=Value(1)),
                    default=Value(0),
                    output_field=CharField(),
                )
            ).order_by('-starts_with_p', 'descripcion')

            data['boards'] = []
            for category in categories:
                boards = Producto.ProductoModel.objects.filter(web=True, idcategoria=26, idsubcategoria=category.id).all().order_by('-fregistro')[0:50]
                serializer = Producto.ProductoSerializer(instance=boards, many=True)
                data['boards'].append(serializer.data)

        elif is_collection:
            categoria = CategoriaModel.objects.filter(nombre__icontains=handle).first()
            data['nombre'] = categoria.nombre
            data['tipo'] = "categoria"
            productos = Producto.ProductoModel.objects.filter(web=True, idcategoria=categoria.id).all()
            serializer = Producto.ProductoSerializer(instance=productos, many=True)
            data['productos'] = serializer.data
        else:
            if subcategoria_id is not None:
                subcategoria = SubcategoriaModel.objects.filter(id=subcategoria_id).first()
                data['nombre'] = subcategoria.descripcion
                data['tipo'] = "subcategoria"
                productos = Producto.ProductoModel.objects.filter(web=True, idsubcategoria=subcategoria.id).all()
                serializer = Producto.ProductoSerializer(instance=productos, many=True)
                data['productos'] = serializer.data

        return data

class CategoriaModel(models.Model):
    nombre = models.CharField(max_length=100)

    models.Field.register_lookup(CategoriaLookup)
    objects = CategoriaManager()

    @property
    def links(self):
        return SubcategoriaModel.objects.filter(idcategoria=self.id)

    @property
    def title(self):
        return self.nombre.capitalize()

    @property
    def url(self):
        return '/collections/' + slugify(self.nombre)# + '-' + str(self.id)

    class Meta:
        managed = False
        db_table = 'categoria'

class CategoriaSerializer(serializers.ModelSerializer):
    links = SubcategoriaSerializer(many=True, read_only=True)
    title = serializers.CharField()
    url = serializers.CharField()

    class Meta:
        model = CategoriaModel
        fields = '__all__'
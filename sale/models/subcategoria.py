from django.db import models
from rest_framework import serializers
from django.utils.text import slugify

class SubcategoriaLookup(models.Lookup):
   lookup_name = 'search'

   def as_mysql(self, compiler, connection):
       lhs, lhs_params = self.process_lhs(compiler, connection)
       rhs, rhs_params = self.process_rhs(compiler, connection)
       params = lhs_params + rhs_params
       return 'MATCH (%s) AGAINST (%s IN BOOLEAN MODE)' % (lhs, rhs), params

class SubcategoriaModel(models.Model):
    idcategoria = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=100)

    models.Field.register_lookup(SubcategoriaLookup)

    @property
    def title(self):
        return self.descripcion.capitalize()

    @property
    def url(self):
        return '/collections/' + slugify(self.descripcion) + '-' + str(self.id) 

    class Meta:
        managed = False
        db_table = 'subcategoria'

class SubcategoriaSerializer(serializers.ModelSerializer):
    title = serializers.CharField()
    url = serializers.CharField()

    class Meta:
        model = SubcategoriaModel
        fields = '__all__'
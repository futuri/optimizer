from django.db import models

class Staticomgcodedxf(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50, blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchId', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'StaticOMGCodeDXF'
        
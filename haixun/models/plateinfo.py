from django.db import models

class Plateinfo(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMID', max_length=50, blank=True, null=True)  # Field name made lowercase.
    platenumber = models.CharField(db_column='PlateNumber', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.CharField(db_column='Width', max_length=50, blank=True, null=True)  # Field name made lowercase.
    height = models.CharField(db_column='Height', max_length=50, blank=True, null=True)  # Field name made lowercase.
    isregular = models.BooleanField(db_column='IsRegular')  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    borderfront = models.CharField(db_column='BorderFront', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderback = models.CharField(db_column='BorderBack', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderleft = models.CharField(db_column='BorderLeft', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderright = models.CharField(db_column='BorderRight', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderfrontold = models.CharField(db_column='BorderFrontOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderbackold = models.CharField(db_column='BorderBackOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderleftold = models.CharField(db_column='BorderLeftOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderrightold = models.CharField(db_column='BorderRightOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    orderid = models.CharField(db_column='OrderID', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PlateInfo'

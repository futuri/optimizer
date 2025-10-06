from django.db import models

class Outrecs(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    orderno = models.BigIntegerField(db_column='OrderNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
    makemodel = models.CharField(db_column='MakeModel', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutwidth = models.CharField(db_column='CutWidth', max_length=50, blank=True, null=True)  # Field name made lowercase.
    sglcabinet = models.CharField(db_column='SglCabinet', max_length=50, blank=True, null=True)  # Field name made lowercase.
    isnotxuanz = models.BooleanField(db_column='IsNotXuanZ')  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50, blank=True, null=True)  # Field name made lowercase.
    barcode = models.CharField(db_column='BarCode', max_length=50, blank=True, null=True)  # Field name made lowercase.
    barcode1 = models.CharField(db_column='BarCode1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark1 = models.CharField(db_column='Remark1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark2 = models.CharField(db_column='Remark2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    vi = models.FloatField(db_column='VI', blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    x = models.FloatField(db_column='X', blank=True, null=True)  # Field name made lowercase.
    y = models.FloatField(db_column='Y', blank=True, null=True)  # Field name made lowercase.
    bitxuanzhuan = models.BigIntegerField(db_column='BitXuanZhuan', blank=True, null=True)  # Field name made lowercase.
    bitoverturn = models.BigIntegerField(db_column='BitOverturn', blank=True, null=True)  # Field name made lowercase.
    downcutpoint = models.BigIntegerField(db_column='DownCutPoint', blank=True, null=True)  # Field name made lowercase.
    paiyno = models.BigIntegerField(db_column='PaiYNo', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    dealername = models.CharField(db_column='DealerName', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OutRecs'

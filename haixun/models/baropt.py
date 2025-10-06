from django.db import models

class Categoryoriginmat(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    catename = models.CharField(db_column='CateName', max_length=255, blank=True, null=True)
    cateparentid = models.BigIntegerField(db_column='CateParentID', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'CategoryOriginMat'

class Originmat(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    originmatcode = models.CharField(db_column='OriginMatCode', max_length=255, blank=True, null=True)
    originmatname = models.CharField(db_column='OriginMatName', max_length=255, blank=True, null=True)
    length = models.FloatField(db_column='Length', blank=True, null=True)
    width = models.FloatField(db_column='Width', blank=True, null=True)
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)
    stocknumber = models.BigIntegerField(db_column='StockNumber', blank=True, null=True)
    color = models.CharField(db_column='Color', max_length=255, blank=True, null=True)
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)
    isoftenuse = models.BooleanField(db_column='IsOftenUse')
    cateid = models.BigIntegerField(db_column='CateID', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'OriginMat'

class Remainmat(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)
    originid = models.BigIntegerField(db_column='OriginId', blank=True, null=True)
    originname = models.CharField(db_column='OriginName', max_length=255, blank=True, null=True)
    length = models.FloatField(db_column='Length', blank=True, null=True)
    width = models.FloatField(db_column='Width', blank=True, null=True)
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)
    stocknumber = models.BigIntegerField(db_column='StockNumber', blank=True, null=True)
    color = models.CharField(db_column='Color', max_length=255, blank=True, null=True)
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'RemainMat'

class Userdesexcel(models.Model):
    id = models.BigIntegerField(db_column='Id', primary_key=True)
    sheetname = models.CharField(db_column='SheetName', max_length=50, blank=True, null=True)
    key = models.CharField(db_column='Key', max_length=50, blank=True, null=True)
    value = models.CharField(db_column='Value', max_length=50, blank=True, null=True)
    userdesexcelname = models.CharField(db_column='UserDesExcelName', max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'UserDesExcel'

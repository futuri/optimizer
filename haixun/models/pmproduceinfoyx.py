from django.db import models

class Pmproduceinfoyx(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    orderno = models.BigIntegerField(db_column='OrderNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.CharField(db_column='Width', max_length=50, blank=True, null=True)  # Field name made lowercase.
    height = models.CharField(db_column='Height', max_length=50, blank=True, null=True)  # Field name made lowercase.
    thickness = models.CharField(db_column='Thickness', max_length=50, blank=True, null=True)  # Field name made lowercase.
    num = models.CharField(db_column='Num', max_length=50, blank=True, null=True)  # Field name made lowercase.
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
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    bandingfront = models.CharField(db_column='BandingFront', max_length=50, blank=True, null=True)  # Field name made lowercase.
    bandingback = models.CharField(db_column='BandingBack', max_length=50, blank=True, null=True)  # Field name made lowercase.
    bandingleft = models.CharField(db_column='BandingLeft', max_length=50, blank=True, null=True)  # Field name made lowercase.
    bandingright = models.CharField(db_column='BandingRight', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    dealername = models.CharField(db_column='DealerName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cabinetname = models.CharField(db_column='CabinetName', max_length=255, blank=True, null=True)  # Field name made lowercase.
    orderid = models.CharField(db_column='OrderID', max_length=50, blank=True, null=True)  # Field name made lowercase.
    sideflag = models.CharField(db_column='SideFlag', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingfronttype = models.CharField(db_column='BandingFrontType', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingbacktype = models.CharField(db_column='BandingBackType', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandinglefttype = models.CharField(db_column='BandingLeftType', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingrighttype = models.CharField(db_column='BandingRightType', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingfrontaction = models.CharField(db_column='BandingFrontAction', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingbackaction = models.CharField(db_column='BandingBackAction', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingleftaction = models.CharField(db_column='BandingLeftAction', max_length=255, blank=True, null=True)  # Field name made lowercase.
    bandingrightaction = models.CharField(db_column='BandingRightAction', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PMProduceInfoYX'

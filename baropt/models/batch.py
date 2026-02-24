from django.db import models
from rest_framework import serializers


class Batch(models.Model):
    batchname = models.CharField(max_length=255, blank=True, null=True)
    batchsavetime = models.DateTimeField(blank=True, null=True)
    batchremark = models.CharField(max_length=255, blank=True, null=True)
    accountid = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = "baropt_batch"


class Outrecs(models.Model):
    orderno = models.BigIntegerField(blank=True, null=True)
    name = models.CharField(max_length=50, blank=True, null=True)
    width = models.FloatField(blank=True, null=True)
    height = models.FloatField(blank=True, null=True)
    thickness = models.FloatField(blank=True, null=True)
    num = models.BigIntegerField(blank=True, null=True)
    makemodel = models.CharField(max_length=50, blank=True, null=True)
    cutwidth = models.CharField(max_length=50, blank=True, null=True)
    sglcabinet = models.CharField(max_length=50, blank=True, null=True)
    isnotxuanz = models.BooleanField(blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    barcode = models.CharField(max_length=50, blank=True, null=True)
    barcode1 = models.CharField(max_length=50, blank=True, null=True)
    remark = models.CharField(max_length=50, blank=True, null=True)
    remark1 = models.CharField(max_length=50, blank=True, null=True)
    remark2 = models.CharField(max_length=50, blank=True, null=True)
    vi = models.FloatField(blank=True, null=True)
    pmid = models.CharField(max_length=50, blank=True, null=True)
    x = models.FloatField(blank=True, null=True)
    y = models.FloatField(blank=True, null=True)
    bitxuanzhuan = models.BigIntegerField(blank=True, null=True)
    bitoverturn = models.BigIntegerField(blank=True, null=True)
    downcutpoint = models.BigIntegerField(blank=True, null=True)
    paiyno = models.BigIntegerField(blank=True, null=True)
    batchid = models.BigIntegerField(blank=True, null=True)
    dealername = models.CharField(max_length=50, blank=True, null=True)
    paiyangmaxnum = models.BigIntegerField(blank=True, null=True)

    class Meta:
        db_table = "baropt_outrecs"


class Optsolution(models.Model):
    originmatinfo = models.CharField(max_length=50, blank=True, null=True)
    lscutsolution = models.TextField(blank=True, null=True)
    yuliao = models.FloatField(blank=True, null=True)
    origmatusenum = models.BigIntegerField(blank=True, null=True)
    userate = models.CharField(max_length=50, blank=True, null=True)
    batchid = models.BigIntegerField(blank=True, null=True)
    originmatcolor = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = "baropt_optsolution"


class Inputpminfo(models.Model):
    orderno = models.BigIntegerField(blank=True, null=True)
    name = models.CharField(max_length=50, blank=True, null=True)
    width = models.FloatField(blank=True, null=True)
    height = models.FloatField(blank=True, null=True)
    thickness = models.FloatField(blank=True, null=True)
    num = models.BigIntegerField(blank=True, null=True)
    makemodel = models.CharField(max_length=50, blank=True, null=True)
    cutwidth = models.CharField(max_length=50, blank=True, null=True)
    sglcabinet = models.CharField(max_length=50, blank=True, null=True)
    isnotxuanz = models.BooleanField(blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    barcode = models.CharField(max_length=100, blank=True, null=True)
    barcode1 = models.CharField(max_length=50, blank=True, null=True)
    remark = models.CharField(max_length=50, blank=True, null=True)
    remark1 = models.CharField(max_length=50, blank=True, null=True)
    remark2 = models.CharField(max_length=50, blank=True, null=True)
    pmid = models.CharField(max_length=50, blank=True, null=True)
    batchid = models.BigIntegerField(blank=True, null=True)
    dealername = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = "baropt_inputpminfo"


class Pmproduceinfo(models.Model):
    orderno = models.BigIntegerField(blank=True, null=True)
    name = models.CharField(max_length=50, blank=True, null=True)
    width = models.CharField(max_length=50, blank=True, null=True)
    height = models.CharField(max_length=50, blank=True, null=True)
    thickness = models.CharField(max_length=50, blank=True, null=True)
    num = models.CharField(max_length=50, blank=True, null=True)
    makemodel = models.CharField(max_length=50, blank=True, null=True)
    cutwidth = models.CharField(max_length=50, blank=True, null=True)
    sglcabinet = models.CharField(max_length=50, blank=True, null=True)
    isnotxuanz = models.BooleanField(blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    barcode = models.CharField(max_length=50, blank=True, null=True)
    barcode1 = models.CharField(max_length=50, blank=True, null=True)
    remark = models.CharField(max_length=50, blank=True, null=True)
    remark1 = models.CharField(max_length=50, blank=True, null=True)
    remark2 = models.CharField(max_length=50, blank=True, null=True)
    pmid = models.CharField(max_length=50, blank=True, null=True)
    bandingfront = models.CharField(max_length=50, blank=True, null=True)
    bandingback = models.CharField(max_length=50, blank=True, null=True)
    bandingleft = models.CharField(max_length=50, blank=True, null=True)
    bandingright = models.CharField(max_length=50, blank=True, null=True)
    batchid = models.BigIntegerField(blank=True, null=True)
    dealername = models.CharField(max_length=50, blank=True, null=True)
    cabinetname = models.CharField(max_length=255, blank=True, null=True)
    orderid = models.CharField(max_length=50, blank=True, null=True)
    sideflag = models.CharField(max_length=255, blank=True, null=True)
    bandingfronttype = models.CharField(max_length=255, blank=True, null=True)
    bandingbacktype = models.CharField(max_length=255, blank=True, null=True)
    bandinglefttype = models.CharField(max_length=255, blank=True, null=True)
    bandingrighttype = models.CharField(max_length=255, blank=True, null=True)
    bandingfrontaction = models.CharField(max_length=255, blank=True, null=True)
    bandingbackaction = models.CharField(max_length=255, blank=True, null=True)
    bandingleftaction = models.CharField(max_length=255, blank=True, null=True)
    bandingrightaction = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = "baropt_pmproduceinfo"


class Orderinfo(models.Model):
    orderid = models.CharField(max_length=255, blank=True, null=True)
    ordername = models.CharField(max_length=50, blank=True, null=True)
    productnumber = models.CharField(max_length=50, blank=True, null=True)
    filename = models.CharField(max_length=50, blank=True, null=True)
    dealername = models.CharField(max_length=50, blank=True, null=True)
    createname = models.CharField(max_length=50, blank=True, null=True)
    dealeraddress = models.CharField(max_length=50, blank=True, null=True)
    dealerphone = models.CharField(max_length=50, blank=True, null=True)
    ordermakedate = models.CharField(max_length=50, blank=True, null=True)
    targetdeliverydate = models.CharField(max_length=50, blank=True, null=True)
    customername = models.CharField(max_length=50, blank=True, null=True)
    customercompany = models.CharField(max_length=50, blank=True, null=True)
    customerphone = models.CharField(max_length=50, blank=True, null=True)
    customeraddress = models.CharField(max_length=50, blank=True, null=True)
    batchid = models.BigIntegerField(blank=True, null=True)
    sglcabinet = models.CharField(max_length=50, blank=True, null=True)
    installcharturl = models.CharField(max_length=1073741823, blank=True, null=True)

    class Meta:
        db_table = "baropt_orderinfo"


class BatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Batch
        fields = "__all__"


class BatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Batch
        fields = "__all__"


class OutrecsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Outrecs
        fields = "__all__"


class OptsolutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Optsolution
        fields = "__all__"


class InputpminfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inputpminfo
        fields = "__all__"


class PmproduceinfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pmproduceinfo
        fields = "__all__"

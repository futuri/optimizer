from django.db import models

class Orderinfo(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    orderid = models.CharField(db_column='OrderID', max_length=255, blank=True, null=True)  # Field name made lowercase.
    ordername = models.CharField(db_column='OrderName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    productnumber = models.CharField(db_column='ProductNumber', max_length=50, blank=True, null=True)  # Field name made lowercase.
    filename = models.CharField(db_column='FileName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    dealername = models.CharField(db_column='DealerName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    createname = models.CharField(db_column='CreateName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    dealeraddress = models.CharField(db_column='DealerAddress', max_length=50, blank=True, null=True)  # Field name made lowercase.
    dealerphone = models.CharField(db_column='DealerPhone', max_length=50, blank=True, null=True)  # Field name made lowercase.
    ordermakedate = models.CharField(db_column='OrderMakeDate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    targetdeliverydate = models.CharField(db_column='TargetDeliveryDate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    customername = models.CharField(db_column='CustomerName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    customercompany = models.CharField(db_column='CustomerCompany', max_length=50, blank=True, null=True)  # Field name made lowercase.
    customerphone = models.CharField(db_column='CustomerPhone', max_length=50, blank=True, null=True)  # Field name made lowercase.
    customeraddress = models.CharField(db_column='CustomerAddress', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    sglcabinet = models.CharField(db_column='SglCabinet', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OrderInfo'

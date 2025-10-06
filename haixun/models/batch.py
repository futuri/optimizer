from django.db import models

class Batch(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    batchname = models.CharField(db_column='BatchName', max_length=255, blank=True, null=True)  # Field name made lowercase.
    batchsavetime = models.CharField(db_column='BatchSaveTime', max_length=19, blank=True, null=True)  # Field name made lowercase.
    batchremark = models.CharField(db_column='BatchRemark', max_length=255, blank=True, null=True)  # Field name made lowercase.
    accountid = models.CharField(db_column='AccountId', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Batch'
from django.db import models

class OptSolution(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    originmatinfo = models.CharField(db_column='OriginMatInfo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    lscutsolution = models.CharField(db_column='LsCutSolution', max_length=1073741823, blank=True, null=True)  # Field name made lowercase.
    yuliao = models.FloatField(db_column='YuLiao', blank=True, null=True)  # Field name made lowercase.
    origmatusenum = models.BigIntegerField(db_column='OrigMatUseNum', blank=True, null=True)  # Field name made lowercase.
    userate = models.CharField(db_column='UseRate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    originmatcolor = models.CharField(db_column='OriginMatColor', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OptSolution'
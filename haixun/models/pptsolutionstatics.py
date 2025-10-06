from django.db import models

class Optsolutionstatics(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    usetotalcount = models.FloatField(db_column='UseTotalCount', blank=True, null=True)  # Field name made lowercase.
    cutpmcount = models.FloatField(db_column='CutPMCount', blank=True, null=True)  # Field name made lowercase.
    useoriginmatstatic = models.CharField(db_column='UseOriginMatStatic', max_length=1073741823, blank=True, null=True)  # Field name made lowercase.
    useknifewidth = models.CharField(db_column='UseKnifeWidth', max_length=50, blank=True, null=True)  # Field name made lowercase.
    totalusecate = models.CharField(db_column='TotalUseCate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OptSolutionStatics'

from django.db import models

class Punchinfo(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    punchcate = models.CharField(db_column='PunchCate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    positionside = models.CharField(db_column='PositionSide', max_length=50, blank=True, null=True)  # Field name made lowercase.
    punchsize = models.FloatField(db_column='PunchSize', blank=True, null=True)  # Field name made lowercase.
    lpunchx = models.FloatField(db_column='LPunchX', blank=True, null=True)  # Field name made lowercase.
    lpunchy = models.FloatField(db_column='LPunchY', blank=True, null=True)  # Field name made lowercase.
    lpunchz = models.FloatField(db_column='LPunchZ', blank=True, null=True)  # Field name made lowercase.
    cutdeepness = models.FloatField(db_column='CutDeepness', blank=True, null=True)  # Field name made lowercase.
    punchlc = models.CharField(db_column='PunchLc', max_length=50, blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PunchInfo'

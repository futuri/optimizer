from django.db import models

class Lmninfoyx(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    positionside = models.CharField(db_column='PositionSide', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutdeepness = models.FloatField(db_column='CutDeepness', blank=True, null=True)  # Field name made lowercase.
    lx = models.FloatField(db_column='LX', blank=True, null=True)  # Field name made lowercase.
    ly = models.FloatField(db_column='LY', blank=True, null=True)  # Field name made lowercase.
    lz = models.FloatField(db_column='LZ', blank=True, null=True)  # Field name made lowercase.
    startlx = models.FloatField(db_column='StartLX', blank=True, null=True)  # Field name made lowercase.
    startly = models.FloatField(db_column='StartLY', blank=True, null=True)  # Field name made lowercase.
    endlx = models.FloatField(db_column='EndLX', blank=True, null=True)  # Field name made lowercase.
    endly = models.FloatField(db_column='EndLY', blank=True, null=True)  # Field name made lowercase.
    movedir = models.CharField(db_column='MoveDir', max_length=50, blank=True, null=True)  # Field name made lowercase.
    movedis = models.FloatField(db_column='MoveDis', blank=True, null=True)  # Field name made lowercase.
    lcate = models.CharField(db_column='LCate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    llc = models.CharField(db_column='LLc', max_length=50, blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    llength = models.FloatField(db_column='LLength', blank=True, null=True)  # Field name made lowercase.
    lwidth = models.FloatField(db_column='LWidth', blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'LMNInfoYX'

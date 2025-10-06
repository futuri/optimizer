from django.db import models

class Hslotinfoyx(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    positionside = models.CharField(db_column='PositionSide', max_length=50, blank=True, null=True)  # Field name made lowercase.
    slotwidth = models.FloatField(db_column='SlotWidth', blank=True, null=True)  # Field name made lowercase.
    cutdeepness = models.FloatField(db_column='CutDeepness', blank=True, null=True)  # Field name made lowercase.
    startlx = models.FloatField(db_column='StartLX', blank=True, null=True)  # Field name made lowercase.
    startly = models.FloatField(db_column='StartLY', blank=True, null=True)  # Field name made lowercase.
    endlx = models.FloatField(db_column='EndLX', blank=True, null=True)  # Field name made lowercase.
    endly = models.FloatField(db_column='EndLY', blank=True, null=True)  # Field name made lowercase.
    slotflag = models.CharField(db_column='SlotFlag', max_length=50, blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    alength = models.FloatField(db_column='ALength', blank=True, null=True)  # Field name made lowercase.
    awidth = models.FloatField(db_column='AWidth', blank=True, null=True)  # Field name made lowercase.
    blength = models.FloatField(db_column='BLength', blank=True, null=True)  # Field name made lowercase.
    bwidth = models.FloatField(db_column='BWidth', blank=True, null=True)  # Field name made lowercase.
    yxjdir = models.CharField(db_column='YXJDir', max_length=255, blank=True, null=True)  # Field name made lowercase.
    yxjflag = models.BigIntegerField(db_column='YXJFlag', blank=True, null=True)  # Field name made lowercase.
    startlz = models.FloatField(db_column='StartLZ', blank=True, null=True)  # Field name made lowercase.
    endlz = models.FloatField(db_column='EndLZ', blank=True, null=True)  # Field name made lowercase.
    slotlc = models.CharField(db_column='SlotLc', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HSlotInfoYX'

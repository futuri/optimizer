from django.db import models

class Edgeinfowithbandingyx(models.Model):
    id = models.BigIntegerField(db_column='ID', primary_key=True)  # Field name made lowercase.
    edgecate = models.CharField(db_column='EdgeCate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    beginhorlx = models.CharField(db_column='BeginHorLx', max_length=50, blank=True, null=True)  # Field name made lowercase.
    beginverly = models.CharField(db_column='BeginVerLy', max_length=50, blank=True, null=True)  # Field name made lowercase.
    endhorlx = models.CharField(db_column='EndHorLx', max_length=50, blank=True, null=True)  # Field name made lowercase.
    endverly = models.CharField(db_column='EndVerLy', max_length=50, blank=True, null=True)  # Field name made lowercase.
    arcrlength = models.CharField(db_column='ArcRLength', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutdeepness = models.CharField(db_column='CutDeepness', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutedgeno = models.BigIntegerField(db_column='CutEdgeNo', blank=True, null=True)  # Field name made lowercase.
    cutmodelno = models.BigIntegerField(db_column='CutModelNo', blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutmodelid = models.CharField(db_column='CutModelId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    xydirection = models.CharField(db_column='XYDirection', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    isoutedge = models.CharField(db_column='IsOutEdge', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutpositionside = models.CharField(db_column='CutPositionSide', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'EdgeInfoWithBandingYX'


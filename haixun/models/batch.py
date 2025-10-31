from django.db import models


class Batch(models.Model):
    batchname = models.CharField(db_column='BatchName', max_length=255, blank=True, null=True)  # Field name made lowercase.
    batchsavetime = models.DateTimeField(db_column='BatchSaveTime', blank=True, null=True)  # Field name made lowercase.
    batchremark = models.CharField(db_column='BatchRemark', max_length=255, blank=True, null=True)  # Field name made lowercase.
    accountid = models.CharField(db_column='AccountId', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Batch'


class Convertoutrecs(models.Model):
    orderno = models.BigIntegerField(db_column='OrderNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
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
    vi = models.FloatField(db_column='VI', blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    x = models.FloatField(db_column='X', blank=True, null=True)  # Field name made lowercase.
    y = models.FloatField(db_column='Y', blank=True, null=True)  # Field name made lowercase.
    bitxuanzhuan = models.BigIntegerField(db_column='BitXuanZhuan', blank=True, null=True)  # Field name made lowercase.
    downcutpoint = models.BigIntegerField(db_column='DownCutPoint', blank=True, null=True)  # Field name made lowercase.
    paiyno = models.BigIntegerField(db_column='PaiYNo', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    dealername = models.CharField(db_column='DealerName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    paiyangmaxnum = models.BigIntegerField(db_column='PaiYangMaxNum', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'ConvertOutRecs'


class Edgeinfo(models.Model):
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
        db_table = 'EdgeInfo'


class Edgeinfowithbanding(models.Model):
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
        db_table = 'EdgeInfoWithBanding'


class Edgeinfowithbandingyx(models.Model):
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


class Edgeinfoyx(models.Model):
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
        db_table = 'EdgeInfoYX'


class Hslotinfo(models.Model):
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
        db_table = 'HSlotInfo'


class Hslotinfoyx(models.Model):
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


class Handleinfo(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfo'


class Handleinfoall(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoAll'


class Handleinfoallyx(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoAllYX'


class Handleinfowithbanding(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoWithBanding'


class Handleinfowithbandingall(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoWithBandingAll'


class Handleinfowithbandingallyx(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoWithBandingAllYX'


class Handleinfowithbandingyx(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoWithBandingYX'


class Handleinfoyx(models.Model):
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
    handletype = models.CharField(db_column='HandleType', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'HandleInfoYX'


class Innerorder(models.Model):
    sys_corp_id = models.CharField(max_length=100, blank=True, null=True)
    erp_guid = models.CharField(max_length=100, blank=True, null=True)
    order_no = models.CharField(max_length=100, blank=True, null=True)
    tel = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    end_user = models.CharField(max_length=100, blank=True, null=True)
    consignee = models.CharField(max_length=100, blank=True, null=True)
    consigneeaddress = models.CharField(db_column='consigneeAddress', max_length=100, blank=True, null=True)  # Field name made lowercase.
    consigneemobile = models.CharField(db_column='consigneeMobile', max_length=100, blank=True, null=True)  # Field name made lowercase.
    ordername = models.CharField(db_column='orderName', max_length=100, blank=True, null=True)  # Field name made lowercase.
    orderremark = models.CharField(db_column='orderRemark', max_length=100, blank=True, null=True)  # Field name made lowercase.
    create_date = models.DateTimeField(blank=True, null=True)
    jiaohuo_date = models.DateTimeField(blank=True, null=True)
    remark = models.CharField(max_length=255, blank=True, null=True)
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'InnerOrder'


class Inputominfo(models.Model):
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50, blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    remark1 = models.CharField(db_column='Remark1', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'InputOMInfo'


class Inputpminfo(models.Model):
    orderno = models.BigIntegerField(db_column='OrderNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
    makemodel = models.CharField(db_column='MakeModel', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutwidth = models.CharField(db_column='CutWidth', max_length=50, blank=True, null=True)  # Field name made lowercase.
    sglcabinet = models.CharField(db_column='SglCabinet', max_length=50, blank=True, null=True)  # Field name made lowercase.
    isnotxuanz = models.BooleanField(db_column='IsNotXuanZ')  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50, blank=True, null=True)  # Field name made lowercase.
    barcode = models.CharField(db_column='BarCode', max_length=100, blank=True, null=True)  # Field name made lowercase.
    barcode1 = models.CharField(db_column='BarCode1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark1 = models.CharField(db_column='Remark1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark2 = models.CharField(db_column='Remark2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    dealername = models.CharField(db_column='DealerName', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'InputPMInfo'


class Lmninfo(models.Model):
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
        db_table = 'LMNInfo'


class Lmninfoyx(models.Model):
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


class Lzqslotinfo(models.Model):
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

    class Meta:
        managed = False
        db_table = 'LZQSlotInfo'


class Lzqslotinfoyx(models.Model):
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

    class Meta:
        managed = False
        db_table = 'LZQSlotInfoYX'


class Optsolution(models.Model):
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


class Optsolutionstatics(models.Model):
    usetotalcount = models.FloatField(db_column='UseTotalCount', blank=True, null=True)  # Field name made lowercase.
    cutpmcount = models.FloatField(db_column='CutPMCount', blank=True, null=True)  # Field name made lowercase.
    useoriginmatstatic = models.CharField(db_column='UseOriginMatStatic', max_length=1073741823, blank=True, null=True)  # Field name made lowercase.
    useknifewidth = models.CharField(db_column='UseKnifeWidth', max_length=50, blank=True, null=True)  # Field name made lowercase.
    totalusecate = models.CharField(db_column='TotalUseCate', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OptSolutionStatics'


class Orderinfo(models.Model):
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
    installcharturl = models.CharField(db_column='InstallChartUrl', max_length=1073741823, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OrderInfo'


class Outrecs(models.Model):
    orderno = models.BigIntegerField(db_column='OrderNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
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
    vi = models.FloatField(db_column='VI', blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    x = models.FloatField(db_column='X', blank=True, null=True)  # Field name made lowercase.
    y = models.FloatField(db_column='Y', blank=True, null=True)  # Field name made lowercase.
    bitxuanzhuan = models.BigIntegerField(db_column='BitXuanZhuan', blank=True, null=True)  # Field name made lowercase.
    bitoverturn = models.BigIntegerField(db_column='BitOverturn', blank=True, null=True)  # Field name made lowercase.
    downcutpoint = models.BigIntegerField(db_column='DownCutPoint', blank=True, null=True)  # Field name made lowercase.
    paiyno = models.BigIntegerField(db_column='PaiYNo', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    dealername = models.CharField(db_column='DealerName', max_length=50, blank=True, null=True)  # Field name made lowercase.
    paiyangmaxnum = models.BigIntegerField(db_column='PaiYangMaxNum', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OutRecs'


class Pmproduceinfo(models.Model):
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
        db_table = 'PMProduceInfo'


class Pmproduceinfoyx(models.Model):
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


class Platedicinfo(models.Model):
    dicinfo = models.CharField(db_column='DicInfo', max_length=255, blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PlateDicInfo'


class Platedicsecinfo(models.Model):
    dicinfo = models.CharField(db_column='DicInfo', max_length=255, blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PlateDicSecInfo'


class Plateinfo(models.Model):
    pmid = models.CharField(db_column='PMID', max_length=50, blank=True, null=True)  # Field name made lowercase.
    platenumber = models.CharField(db_column='PlateNumber', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.CharField(db_column='Width', max_length=50, blank=True, null=True)  # Field name made lowercase.
    height = models.CharField(db_column='Height', max_length=50, blank=True, null=True)  # Field name made lowercase.
    isregular = models.BooleanField(db_column='IsRegular')  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    borderfront = models.CharField(db_column='BorderFront', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderback = models.CharField(db_column='BorderBack', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderleft = models.CharField(db_column='BorderLeft', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderright = models.CharField(db_column='BorderRight', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderfrontold = models.CharField(db_column='BorderFrontOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderbackold = models.CharField(db_column='BorderBackOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderleftold = models.CharField(db_column='BorderLeftOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    borderrightold = models.CharField(db_column='BorderRightOld', max_length=50, blank=True, null=True)  # Field name made lowercase.
    orderid = models.CharField(db_column='OrderID', max_length=255, blank=True, null=True)  # Field name made lowercase.
    erpmaterialguid = models.CharField(db_column='ErpMaterialGuid', max_length=100, blank=True, null=True)  # Field name made lowercase.
    erpmaterialcode = models.CharField(db_column='ErpMaterialCode', max_length=100, blank=True, null=True)  # Field name made lowercase.
    erpstockguid = models.CharField(db_column='ErpStockGuid', max_length=100, blank=True, null=True)  # Field name made lowercase.
    erporderguid = models.CharField(db_column='ErpOrderGuid', max_length=100, blank=True, null=True)  # Field name made lowercase.
    productnumber = models.CharField(db_column='ProductNumber', max_length=100, blank=True, null=True)  # Field name made lowercase.
    doordir = models.CharField(db_column='DoorDir', max_length=100, blank=True, null=True)  # Field name made lowercase.
    materialname = models.CharField(db_column='MaterialName', max_length=255, blank=True, null=True)  # Field name made lowercase.
    plateflag = models.CharField(db_column='PlateFlag', max_length=255, blank=True, null=True)  # Field name made lowercase.
    gongyi = models.CharField(db_column='Gongyi', max_length=255, blank=True, null=True)  # Field name made lowercase.
    plateremark = models.CharField(db_column='PlateRemark', max_length=255, blank=True, null=True)  # Field name made lowercase.
    cabinetsortnumber = models.CharField(db_column='CabinetSortNumber', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PlateInfo'


class Punchinfo(models.Model):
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


class Punchinfoyx(models.Model):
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
        db_table = 'PunchInfoYX'


class Sawcutinfo(models.Model):
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50, blank=True, null=True)  # Field name made lowercase.
    isnotxuanz = models.BooleanField(db_column='IsNotXuanZ')  # Field name made lowercase.
    x = models.FloatField(db_column='X', blank=True, null=True)  # Field name made lowercase.
    y = models.FloatField(db_column='Y', blank=True, null=True)  # Field name made lowercase.
    bitxuanzhuan = models.BigIntegerField(db_column='BitXuanZhuan', blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    cutusesaw = models.BooleanField(db_column='CutUseSaw')  # Field name made lowercase.
    cutusesawtype = models.BigIntegerField(db_column='CutUseSawType', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark1 = models.CharField(db_column='Remark1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    remark2 = models.CharField(db_column='Remark2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    paiyangmaxnum = models.BigIntegerField(db_column='PaiYangMaxNum', blank=True, null=True)  # Field name made lowercase.
    paiyno = models.BigIntegerField(db_column='PaiYNo', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SawCutInfo'


class Slotinfo(models.Model):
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

    class Meta:
        managed = False
        db_table = 'SlotInfo'


class Slotinfomdy(models.Model):
    positionside = models.CharField(db_column='PositionSide', max_length=50, blank=True, null=True)  # Field name made lowercase.
    slotwidth = models.FloatField(db_column='SlotWidth', blank=True, null=True)  # Field name made lowercase.
    cutdeepness = models.FloatField(db_column='CutDeepness', blank=True, null=True)  # Field name made lowercase.
    startlx = models.FloatField(db_column='StartLX', blank=True, null=True)  # Field name made lowercase.
    startly = models.FloatField(db_column='StartLY', blank=True, null=True)  # Field name made lowercase.
    startlz = models.FloatField(db_column='StartLZ', blank=True, null=True)  # Field name made lowercase.
    endlx = models.FloatField(db_column='EndLX', blank=True, null=True)  # Field name made lowercase.
    endly = models.FloatField(db_column='EndLY', blank=True, null=True)  # Field name made lowercase.
    endlz = models.FloatField(db_column='EndLZ', blank=True, null=True)  # Field name made lowercase.
    pmid = models.CharField(db_column='PMId', max_length=50, blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchID', blank=True, null=True)  # Field name made lowercase.
    slotlc = models.CharField(db_column='SlotLc', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SlotInfoMDY'


class Slotinfoyx(models.Model):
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

    class Meta:
        managed = False
        db_table = 'SlotInfoYX'


class Staticomgcodedxf(models.Model):
    name = models.CharField(db_column='Name', max_length=50, blank=True, null=True)  # Field name made lowercase.
    width = models.FloatField(db_column='Width', blank=True, null=True)  # Field name made lowercase.
    height = models.FloatField(db_column='Height', blank=True, null=True)  # Field name made lowercase.
    thickness = models.FloatField(db_column='Thickness', blank=True, null=True)  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50, blank=True, null=True)  # Field name made lowercase.
    num = models.BigIntegerField(db_column='Num', blank=True, null=True)  # Field name made lowercase.
    batchid = models.BigIntegerField(db_column='BatchId', blank=True, null=True)  # Field name made lowercase.
    remark1 = models.CharField(db_column='Remark1', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'StaticOMGCodeDXF'


class Swslotinfo(models.Model):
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
    startlz = models.FloatField(db_column='StartLZ', blank=True, null=True)  # Field name made lowercase.
    endlz = models.FloatField(db_column='EndLZ', blank=True, null=True)  # Field name made lowercase.
    slotcate = models.CharField(db_column='SlotCate', max_length=255, blank=True, null=True)  # Field name made lowercase.
    slotlc = models.CharField(db_column='SlotLc', max_length=255, blank=True, null=True)  # Field name made lowercase.
    reverse = models.FloatField(db_column='Reverse', blank=True, null=True)  # Field name made lowercase.
    offset = models.FloatField(db_column='Offset', blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SwSlotInfo'


class Swslotinfoyx(models.Model):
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
    startlz = models.FloatField(db_column='StartLZ', blank=True, null=True)  # Field name made lowercase.
    endlz = models.FloatField(db_column='EndLZ', blank=True, null=True)  # Field name made lowercase.
    slotcate = models.CharField(db_column='SlotCate', max_length=255, blank=True, null=True)  # Field name made lowercase.
    slotlc = models.CharField(db_column='SlotLc', max_length=255, blank=True, null=True)  # Field name made lowercase.
    reverse = models.FloatField(db_column='Reverse', blank=True, null=True)  # Field name made lowercase.
    offset = models.FloatField(db_column='Offset', blank=True, null=True)  # Field name made lowercase.
    remark = models.CharField(db_column='Remark', max_length=255, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SwSlotInfoYX'

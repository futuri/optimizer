from django.db import models
from rest_framework import serializers

class Acceso(models.Model):
    valor = models.CharField(max_length=20, blank=True, null=True)
    menu = models.CharField(max_length=20, blank=True, null=True)
    orden = models.IntegerField(blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'acceso'


class AccesoNiveles(models.Model):
    valor = models.CharField(max_length=20)
    submenu = models.CharField(max_length=30)
    idacceso = models.IntegerField()
    estado = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'acceso_niveles'


class AccesoNivelesUsuario(models.Model):
    idacceson = models.IntegerField()
    iduser = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'acceso_niveles_usuario'


class AccesoUsuario(models.Model):
    idacceso = models.IntegerField()
    iduser = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'acceso_usuario'


class AfectacionIgv(models.Model):
    id = models.CharField(primary_key=True, max_length=3)
    descripcion = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'afectacion_igv'


class Anulados(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField()
    femision = models.DateField(blank=True, null=True)
    fdocumento = models.DateField(blank=True, null=True)
    identificador = models.CharField(max_length=20, blank=True, null=True)
    ticket = models.CharField(max_length=20, blank=True, null=True)
    filename = models.CharField(max_length=50, blank=True, null=True)
    has_xml = models.IntegerField(blank=True, null=True)
    has_cdr = models.IntegerField(blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    tipo_estado = models.CharField(max_length=2, blank=True, null=True)
    respuesta_sunat = models.TextField(blank=True, null=True)
    validado = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'anulados'


class AnuladosDetalle(models.Model):
    idanulado = models.IntegerField(blank=True, null=True)
    idventa = models.IntegerField(blank=True, null=True)
    idnota = models.IntegerField(blank=True, null=True)
    motivo = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'anulados_detalle'


class ArqueoCaja(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    finicial = models.DateTimeField(blank=True, null=True)
    ffinal = models.DateTimeField(blank=True, null=True)
    minicial = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    mfinal = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    ventas = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    compras = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    ingresos = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    gastos = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'arqueo_caja'


class ArqueoDetalle(models.Model):
    idarqueo = models.IntegerField(blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    importe = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'arqueo_detalle'


class Bonificados(models.Model):
    iduser = models.IntegerField(blank=True, null=True)
    anuo = models.CharField(max_length=5, blank=True, null=True)
    mes = models.CharField(max_length=2, blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    monto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'bonificados'


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'categoria'


class Cliente(models.Model):
    tdocumento = models.CharField(max_length=3, blank=True, null=True)
    nombres = models.CharField(max_length=200, blank=True, null=True)
    documento = models.CharField(max_length=15, blank=True, null=True)
    pais = models.CharField(max_length=2, blank=True, null=True)
    departamento = models.CharField(max_length=3, blank=True, null=True)
    provincia = models.CharField(max_length=5, blank=True, null=True)
    distrito = models.CharField(max_length=8, blank=True, null=True)
    direccion = models.CharField(max_length=100, blank=True, null=True)
    telefono = models.CharField(max_length=50, blank=True, null=True)
    email = models.CharField(max_length=50, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cliente'


class Cobros(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    idnventa = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=10, decimal_places=3, blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    idarqueoc = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cobros'


class CobrosCpe(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    idventa = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=10, decimal_places=3, blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    idarqueoc = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cobros_cpe'


class CobrosNota(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    idnota = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=10, decimal_places=3, blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    idarqueoc = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cobros_nota'


class Compra(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    comprobante = models.CharField(max_length=5, blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)
    moneda = models.CharField(max_length=3, blank=True, null=True)
    idproveedor = models.IntegerField(blank=True, null=True)
    proveedor = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    tdscto = models.FloatField(blank=True, null=True)
    tcargo = models.FloatField(blank=True, null=True)
    tgravado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tinafecto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    texonerado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tigv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    percepcion = models.TextField(blank=True, null=True)
    descuento = models.TextField(blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'compra'


class CompraDetalle(models.Model):
    idcompra = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    impuesto = models.IntegerField(blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    fvencimiento = models.DateField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'compra_detalle'



class Despacho(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    tcomprobante = models.CharField(max_length=3, blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    hemision = models.TimeField(blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)
    idtmodo_traslado = models.CharField(max_length=3, blank=True, null=True)
    idtmotivo_traslado = models.CharField(max_length=3, blank=True, null=True)
    descripcion_traslado = models.CharField(max_length=255, blank=True, null=True)
    fenvio = models.DateField(blank=True, null=True)
    unidad_peso = models.CharField(max_length=5, blank=True, null=True)
    peso_total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    paquetes = models.IntegerField(blank=True, null=True)
    codigo_origen = models.CharField(max_length=4, blank=True, null=True)
    ubigeo_origen = models.CharField(max_length=8, blank=True, null=True)
    direccion_origen = models.CharField(max_length=100, blank=True, null=True)
    codigo_entrega = models.CharField(max_length=4, blank=True, null=True)
    ubigeo_entrega = models.CharField(max_length=8, blank=True, null=True)
    direccion_entrega = models.CharField(max_length=100, blank=True, null=True)
    m1l = models.IntegerField(blank=True, null=True)
    tdocumento_transporte = models.CharField(max_length=3, blank=True, null=True)
    ndocumento_transporte = models.CharField(max_length=15, blank=True, null=True)
    nombres_transporte = models.CharField(max_length=200, blank=True, null=True)
    licencia_conducir = models.CharField(max_length=50, blank=True, null=True)
    placa = models.CharField(max_length=15, blank=True, null=True)
    filename = models.CharField(max_length=50)
    ticket = models.CharField(max_length=50, blank=True, null=True)
    frecepcion = models.TextField(blank=True, null=True)
    qr = models.TextField(blank=True, null=True)
    has_xml = models.IntegerField(blank=True, null=True)
    has_pdf = models.IntegerField(blank=True, null=True)
    has_cdr = models.IntegerField(blank=True, null=True)
    tipo_estado = models.CharField(max_length=2, blank=True, null=True)
    respuesta_sunat = models.TextField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'despacho'


class DespachoDetalle(models.Model):
    iddespacho = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'despacho_detalle'


class Empresa(models.Model):
    codigo = models.CharField(max_length=4, blank=True, null=True)
    ruc = models.CharField(max_length=12, blank=True, null=True)
    empresa = models.CharField(max_length=200, blank=True, null=True)
    ncomercial = models.CharField(max_length=100, blank=True, null=True)
    producto = models.IntegerField(blank=True, null=True)
    dscto = models.IntegerField(blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    igv = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    isc = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    icbper = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    logo = models.CharField(max_length=100, blank=True, null=True)
    lticket = models.CharField(max_length=100, blank=True, null=True)
    pie = models.TextField(blank=True, null=True)
    time = models.IntegerField(blank=True, null=True)
    pestablecimiento = models.IntegerField(blank=True, null=True)
    token_api = models.CharField(max_length=150, blank=True, null=True)
    ruta_api = models.CharField(max_length=150, blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    envio_automatico = models.IntegerField(blank=True, null=True)
    envio_boleta = models.IntegerField(blank=True, null=True)
    envio_guia = models.IntegerField(blank=True, null=True)
    usuario_soap = models.CharField(max_length=20, blank=True, null=True)
    clave_soap = models.CharField(max_length=20, blank=True, null=True)
    certificado = models.CharField(max_length=50, blank=True, null=True)
    certificado_clave = models.CharField(max_length=50, blank=True, null=True)
    certificado_vence = models.DateField(blank=True, null=True)
    edicion = models.IntegerField(blank=True, null=True)
    id_validador = models.CharField(max_length=200, blank=True, null=True)
    secret_validador = models.CharField(max_length=200, blank=True, null=True)
    token_validador = models.TextField(blank=True, null=True)
    fecha_validador = models.DateTimeField(blank=True, null=True)
    expires_validador = models.IntegerField(blank=True, null=True)
    id_gre = models.CharField(max_length=200, blank=True, null=True)
    secret_gre = models.CharField(max_length=200, blank=True, null=True)
    token_gre = models.TextField(blank=True, null=True)
    fecha_gre = models.DateTimeField(blank=True, null=True)
    expires_gre = models.IntegerField(blank=True, null=True)
    sucursales = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'empresa'


class Establecimientos(models.Model):
    codigo = models.CharField(max_length=4, blank=True, null=True)
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    iddepartamento = models.CharField(max_length=2, blank=True, null=True)
    idprovincia = models.CharField(max_length=4, blank=True, null=True)
    iddistrito = models.CharField(max_length=6, blank=True, null=True)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    telefono = models.CharField(max_length=100, blank=True, null=True)
    logoe = models.TextField(blank=True, null=True)
    logot = models.TextField(blank=True, null=True)
    estado = models.IntegerField()
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'establecimientos'


class Gasto(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    comprobante = models.CharField(max_length=5, blank=True, null=True)
    numero = models.CharField(max_length=30, blank=True, null=True)
    idproveedor = models.IntegerField(blank=True, null=True)
    proveedor = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    motivo = models.CharField(max_length=200, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=10, decimal_places=3)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    idarqueoc = models.IntegerField()
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'gasto'


class Ingreso(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    comprobante = models.CharField(max_length=5, blank=True, null=True)
    numero = models.CharField(max_length=30, blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    motivo = models.CharField(max_length=200, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=10, decimal_places=3)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    idarqueoc = models.IntegerField()
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ingreso'


class Inventarios(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    stock = models.FloatField(blank=True, null=True)
    venta = models.DecimalField(max_digits=12, decimal_places=4, blank=True, null=True)
    pventa = models.DecimalField(max_digits=12, decimal_places=4, blank=True, null=True)
    pblister = models.DecimalField(max_digits=12, decimal_places=4, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'inventarios'


class Kardex(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    fecha = models.DateField(blank=True, null=True)
    idmtraslado = models.IntegerField()
    concepto = models.CharField(max_length=100, blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    entradaf = models.FloatField(blank=True, null=True)
    salidaf = models.FloatField(blank=True, null=True)
    saldof = models.FloatField()
    costo = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    entradav = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    salidav = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    saldov = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    documento = models.CharField(max_length=30, blank=True, null=True)
    nventa = models.CharField(max_length=15, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'kardex'


class Lote(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nlote = models.CharField(max_length=50)
    fvencimiento = models.DateField()
    inicial = models.FloatField(blank=True, null=True)
    stock = models.FloatField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'lote'


class Marca(models.Model):
    nombre = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'marca'


class ModoPago(models.Model):
    nmpago = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'modo_pago'


class MotivoTraslado(models.Model):
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    tipo = models.CharField(max_length=1, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'motivo_traslado'


class Movimientos(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    idmtraslado = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    igv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    dadicional = models.TextField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'movimientos'


class MovimientosDetalle(models.Model):
    idmovimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    clote = models.CharField(max_length=20, blank=True, null=True)
    fvencimiento = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'movimientos_detalle'


class Nota(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField()
    iduser = models.IntegerField(blank=True, null=True)
    grupo = models.CharField(max_length=2, blank=True, null=True)
    tcomprobante = models.CharField(max_length=3, blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)
    moneda = models.CharField(max_length=5, blank=True, null=True)
    tnota = models.CharField(max_length=3, blank=True, null=True)
    motivo = models.CharField(max_length=200, blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    hemision = models.TimeField(blank=True, null=True)
    dscto = models.FloatField(blank=True, null=True)
    cargo = models.FloatField(blank=True, null=True)
    tgravado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tinafecto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    texonerado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tigv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    idventa = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    cuotas = models.IntegerField(blank=True, null=True)
    mcuota = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pcuota = models.CharField(max_length=20, blank=True, null=True)
    fpago = models.DateField(blank=True, null=True)
    filename = models.CharField(max_length=50, blank=True, null=True)
    hash = models.CharField(max_length=255, blank=True, null=True)
    has_xml = models.IntegerField(blank=True, null=True)
    has_pdf = models.IntegerField(blank=True, null=True)
    has_cdr = models.IntegerField(blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    tipo_estado = models.CharField(max_length=2, blank=True, null=True)
    respuesta_sunat = models.TextField(blank=True, null=True)
    rectificar = models.IntegerField()
    respuesta_rectificar = models.TextField(blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'nota'


class NotaDetalle(models.Model):
    idnota = models.IntegerField(blank=True, null=True)
    idestablecimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    valoru = models.DecimalField(max_digits=10, decimal_places=6, blank=True, null=True)
    tprecio = models.CharField(max_length=3, blank=True, null=True)
    preciou = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tafectacion = models.IntegerField(blank=True, null=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    igv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    clote = models.CharField(max_length=20, blank=True, null=True)
    fvencimiento = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'nota_detalle'


class Nventa(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField()
    iduser = models.IntegerField(blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)
    moneda = models.CharField(max_length=3, blank=True, null=True)
    formato = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    hemision = models.TimeField(blank=True, null=True)
    fvencimiento = models.DateField(blank=True, null=True)
    peso = models.FloatField(blank=True, null=True)
    dscto = models.FloatField(blank=True, null=True)
    cargo = models.FloatField(blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    izipay = models.FloatField(blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    cuotas = models.IntegerField(blank=True, null=True)
    mcuota = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pcuota = models.CharField(max_length=20, blank=True, null=True)
    fpago = models.DateField(blank=True, null=True)
    lote = models.IntegerField()
    emitido = models.CharField(max_length=15, blank=True, null=True)
    proyecto = models.CharField(max_length=100, blank=True, null=True)
    cancelado = models.IntegerField(blank=True, null=True)
    mcancelado = models.FloatField(blank=True, null=True)
    ucancelado = models.IntegerField(blank=True, null=True)
    fcancelado = models.DateTimeField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'nventa'


class NventaDetalle(models.Model):
    idnventa = models.IntegerField(blank=True, null=True)
    idestablecimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    mdscto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    clote = models.CharField(max_length=20, blank=True, null=True)
    fvencimiento = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'nventa_detalle'


class Pagos(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    idcompra = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    mpago = models.IntegerField(blank=True, null=True)
    idarqueoc = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'pagos'


class Pedido(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    tipo = models.TextField(blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    peso = models.FloatField(blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    igv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tvalidez = models.TextField(blank=True, null=True)
    tentrega = models.TextField(blank=True, null=True)
    proyecto = models.CharField(max_length=100, blank=True, null=True)
    proyecto_id = models.CharField(max_length=30, blank=True, null=True)
    archivo = models.TextField(blank=True, null=True)
    proceso = models.CharField(max_length=15, blank=True, null=True)
    subtipo = models.CharField(max_length=1, blank=True, null=True)
    cancelado = models.IntegerField(blank=True, null=True)
    mcancelado = models.FloatField(blank=True, null=True)
    ucancelado = models.IntegerField(blank=True, null=True)
    fcancelado = models.DateTimeField(blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)
    emitido = models.CharField(max_length=15, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'pedido'


class PedidoDetalle(models.Model):
    idpedido = models.IntegerField(blank=True, null=True)
    idestablecimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    factor = models.IntegerField(blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    dscto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'pedido_detalle'


class PedidoHistorial(models.Model):
    iduser = models.IntegerField(blank=True, null=True)
    idpedido = models.IntegerField(blank=True, null=True)
    proceso = models.CharField(max_length=15, blank=True, null=True)
    finicio = models.DateField(blank=True, null=True)
    hinicio = models.TimeField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'pedido_historial'


class Periodos(models.Model):
    anuo = models.CharField(max_length=5)

    class Meta:
        managed = False
        db_table = 'periodos'


class Producto(models.Model):
    tipo = models.CharField(max_length=1, blank=True, null=True)
    idcategoria = models.IntegerField(blank=True, null=True)
    idsubcategoria = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=250, blank=True, null=True)
    idmarca = models.IntegerField(blank=True, null=True)
    umedidav = models.CharField(max_length=4, blank=True, null=True)
    umedidac = models.CharField(max_length=4, blank=True, null=True)
    umedidab = models.CharField(max_length=4, blank=True, null=True)
    codbarra = models.CharField(max_length=20, blank=True, null=True)
    mstock = models.FloatField(blank=True, null=True)
    tafectacion = models.CharField(max_length=3, blank=True, null=True)
    moneda = models.CharField(max_length=3, blank=True, null=True)
    compra = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    venta = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    factor = models.IntegerField(blank=True, null=True)
    pcompra = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pventa = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    factorb = models.IntegerField(blank=True, null=True)
    pblister = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    lote = models.IntegerField()
    informacion = models.TextField(blank=True, null=True)
    ruta = models.TextField(blank=True, null=True)
    peso = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    codigo = models.CharField(max_length=20, blank=True, null=True)
    clave = models.CharField(max_length=20, blank=True, null=True)
    web = models.IntegerField(blank=True, null=True)
    desarrollador = models.TextField(blank=True, null=True)
    largo = models.IntegerField(blank=True, null=True)
    ancho = models.IntegerField(blank=True, null=True)
    espesor = models.IntegerField(blank=True, null=True)
    td1 = models.IntegerField(blank=True, null=True)
    td2 = models.IntegerField(blank=True, null=True)
    rotacion = models.IntegerField(blank=True, null=True)
    cuarto = models.IntegerField(blank=True, null=True)
    medio = models.IntegerField(blank=True, null=True)
    canto = models.CharField(max_length=1, blank=True, null=True)
    fregistro = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'producto'

    @property
    def precio(self):
        if self.moneda == "USD":
            tcambio = Empresa.objects.filter(id=1).values('tcambio').first()['tcambio']
            return round(self.pventa * tcambio, 2)
        return self.pventa

class ProductoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Producto
        fields = '__all__'

class Proveedor(models.Model):
    tdocumento = models.CharField(max_length=3, blank=True, null=True)
    nombres = models.CharField(max_length=200, blank=True, null=True)
    documento = models.CharField(max_length=15, blank=True, null=True)
    pais = models.CharField(max_length=5, blank=True, null=True)
    departamento = models.CharField(max_length=3, blank=True, null=True)
    provincia = models.CharField(max_length=5, blank=True, null=True)
    distrito = models.CharField(max_length=8, blank=True, null=True)
    direccion = models.CharField(max_length=100, blank=True, null=True)
    telefono = models.CharField(max_length=50, blank=True, null=True)
    email = models.CharField(max_length=50, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'proveedor'


class Resumenes(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    fdocumento = models.DateField(blank=True, null=True)
    tproceso = models.IntegerField(blank=True, null=True)
    identificador = models.CharField(max_length=20, blank=True, null=True)
    ticket = models.CharField(max_length=20, blank=True, null=True)
    filename = models.CharField(max_length=50, blank=True, null=True)
    has_xml = models.IntegerField(blank=True, null=True)
    has_cdr = models.IntegerField(blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    tipo_estado = models.CharField(max_length=2, blank=True, null=True)
    respuesta_sunat = models.TextField(blank=True, null=True)
    validado = models.IntegerField()
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'resumenes'


class ResumenesDetalle(models.Model):
    idresumen = models.IntegerField(blank=True, null=True)
    condicion = models.IntegerField(blank=True, null=True)
    idventa = models.IntegerField(blank=True, null=True)
    idnota = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'resumenes_detalle'


class Series(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    tcomprobante = models.CharField(max_length=3, blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'series'


class Solicitud(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    idproveedor = models.IntegerField(blank=True, null=True)
    proveedor = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'solicitud'


class SolicitudDetalle(models.Model):
    idsolicitud = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'solicitud_detalle'


class Subcategoria(models.Model):
    idcategoria = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'subcategoria'


class Tcomprobante(models.Model):
    id = models.CharField(primary_key=True, max_length=3)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    formulario = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tcomprobante'


class TdocumentoIdentidad(models.Model):
    id = models.CharField(primary_key=True, max_length=3)
    descripcion = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tdocumento_identidad'


class TipoCredito(models.Model):
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    estado = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tipo_credito'


class TipoDebito(models.Model):
    id = models.IntegerField(primary_key=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    estado = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tipo_debito'


class TipoEstado(models.Model):
    id = models.CharField(primary_key=True, max_length=2, db_collation='utf8mb4_unicode_ci')
    descripcion = models.CharField(max_length=255, db_collation='utf8mb4_unicode_ci')
    badge = models.CharField(max_length=20, db_collation='utf8mb4_unicode_ci')

    class Meta:
        managed = False
        db_table = 'tipo_estado'


class TipoGasto(models.Model):
    descripcion = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tipo_gasto'


class TipoIngreso(models.Model):
    descripcion = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tipo_ingreso'


class TmodoTraslado(models.Model):
    id = models.CharField(primary_key=True, max_length=255)
    descripcion = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tmodo_traslado'


class TmotivoTraslado(models.Model):
    id = models.CharField(primary_key=True, max_length=255)
    descripcion = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'tmotivo_traslado'


class Traslados(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    iduser = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField(blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    idestablecimientod = models.IntegerField(blank=True, null=True)
    frecepcion = models.DateField(blank=True, null=True)
    urecepcion = models.IntegerField(blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'traslados'


class TrasladosDetalle(models.Model):
    idtraslado = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    clote = models.CharField(max_length=20, blank=True, null=True)
    fvencimiento = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'traslados_detalle'


class TunidadMedida(models.Model):
    nro = models.CharField(max_length=4, blank=True, null=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tunidad_medida'


class Usuario(models.Model):
    nombres = models.CharField(max_length=200, blank=True, null=True)
    usuario = models.CharField(max_length=100, blank=True, null=True)
    clave = models.CharField(max_length=100, blank=True, null=True)
    idestablecimiento = models.TextField(blank=True, null=True)
    tipo = models.CharField(max_length=10, blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField()
    fedicion = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'usuario'


class Venta(models.Model):
    idestablecimiento = models.IntegerField(blank=True, null=True)
    nulo = models.IntegerField()
    iduser = models.IntegerField(blank=True, null=True)
    grupo = models.CharField(max_length=2, blank=True, null=True)
    tcomprobante = models.CharField(max_length=3, blank=True, null=True)
    serie = models.CharField(max_length=5, blank=True, null=True)
    numero = models.IntegerField(blank=True, null=True)
    toperacion = models.CharField(max_length=5, blank=True, null=True)
    moneda = models.CharField(max_length=3, blank=True, null=True)
    idcliente = models.IntegerField(blank=True, null=True)
    cliente = models.CharField(max_length=100, blank=True, null=True)
    femision = models.DateField(blank=True, null=True)
    hemision = models.TimeField(blank=True, null=True)
    fvencimiento = models.DateField(blank=True, null=True)
    tdscto = models.FloatField(blank=True, null=True)
    tcargo = models.FloatField(blank=True, null=True)
    tgravado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tinafecto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    texonerado = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tigv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importeini = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tcambio = models.DecimalField(max_digits=5, decimal_places=3, blank=True, null=True)
    izipay = models.FloatField(blank=True, null=True)
    estado = models.IntegerField(blank=True, null=True)
    tpago = models.IntegerField(blank=True, null=True)
    cuotas = models.IntegerField(blank=True, null=True)
    mcuota = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pcuota = models.CharField(max_length=20, blank=True, null=True)
    fpago = models.DateField(blank=True, null=True)
    lote = models.IntegerField(blank=True, null=True)
    proyecto = models.CharField(max_length=100, blank=True, null=True)
    filename = models.CharField(max_length=50, blank=True, null=True)
    hash = models.CharField(max_length=255, blank=True, null=True)
    has_xml = models.IntegerField(blank=True, null=True)
    has_pdf = models.IntegerField(blank=True, null=True)
    has_cdr = models.IntegerField(blank=True, null=True)
    tipo_soap = models.CharField(max_length=2, blank=True, null=True)
    tipo_estado = models.CharField(max_length=2, blank=True, null=True)
    respuesta_sunat = models.TextField(blank=True, null=True)
    rectificar = models.IntegerField()
    respuesta_rectificar = models.TextField(blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    fregistro = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'venta'


class VentaDetalle(models.Model):
    idventa = models.IntegerField(blank=True, null=True)
    idestablecimiento = models.IntegerField(blank=True, null=True)
    idproducto = models.IntegerField(blank=True, null=True)
    descripcion = models.CharField(max_length=200, blank=True, null=True)
    unidad = models.CharField(max_length=5, blank=True, null=True)
    cantidad = models.FloatField(blank=True, null=True)
    valoru = models.DecimalField(max_digits=16, decimal_places=6, blank=True, null=True)
    tprecio = models.CharField(max_length=3, blank=True, null=True)
    preciou = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tafectacion = models.IntegerField(blank=True, null=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    igv = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    almacen = models.IntegerField(blank=True, null=True)
    calmacen = models.FloatField(blank=True, null=True)
    palmacen = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    lote = models.CharField(max_length=50, blank=True, null=True)
    clote = models.CharField(max_length=20, blank=True, null=True)
    fvencimiento = models.CharField(max_length=50, blank=True, null=True)
    descuentos = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'venta_detalle'

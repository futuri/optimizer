from django.db import models
from rest_framework import serializers
from datetime import datetime, timedelta
from .pedido_detalle import PedidoDetalleModel, PedidoDetalleSerializer
from order.models.order import OrderModel
from product.models.producto import ProductoModel, ProductoSerializer
from sale.models.cliente import ClienteModel, ClienteSerializer
from django.db.models import Q, F
from api.utils import RUC
import math
import decimal
import os
import jwt
from django.conf import settings

class PedidoManager(models.Manager):
    RUC_ID = 6
    DNI_ID = 1
    CLIENTES_WEB = 32
    HORA_VALIDEZ = '08:00:00'
    HORA_VALIDEZ_INT = 8

    def order(self, cart_id, customer_id=None):
        data = {}

        pedido = PedidoModel.objects.filter(id=cart_id).order_by('-id').values('idcliente').first()
        #exists = ClienteModel.objects.filter(id=pedido.idcliente, email=customer['email'], telefono=customer['phone']).exists()

        exists = False
        if customer_id:
            customer = CustomerModel.objects.filter(id=customer_id).values("email", "phone").first()
            exists = ClienteModel.objects.filter(id=pedido['idcliente'], email=customer['email'], telefono=customer['phone']).exists()

            if exists:
                data = self.retrieve(id=cart_id)

        return data

    def retrieve(self, **filter):
        data = {}

        pedido = PedidoModel.objects.filter(**filter).order_by('-id').first()

        if pedido:
            ##print(pedido.tvalidez)
            #comparo fecha de validacion
            tvalidez = datetime.strptime(pedido.tvalidez, "%Y-%m-%d %H:%M:%S")
            ##print(tvalidez)
            ##print(datetime.now())
            if datetime.now() < tvalidez:
                data = {
                    'item_count': 0,
                    'total_price': 0.0
                }
                serializer = PedidoSerializer(instance=pedido, many=False)
                data.update(serializer.data)

                pedido_detalle = PedidoDetalleModel.objects.filter(idpedido=pedido.id).all()
                serializer = PedidoDetalleSerializer(instance=pedido_detalle, many=True)
                data['items'] = serializer.data

                for item in data['items']:
                    data["item_count"] += int(item["cantidad"]) if item["cantidad"] else 0
                    data["total_price"] += float(item["importe"]) if item["importe"] else 0.0

        return data

    def add(self, cart_id, items, customer_id=None):
        #tcambio = EmpresaModel.objects.filter(id=1).first().tcambio

        cliente = ClienteModel.objects.filter(id=self.CLIENTES_WEB).first()

        #reviso que un no sea las 8 AM
        if datetime.now().hour < self.HORA_VALIDEZ_INT:
            tvalidez = datetime.now().strftime("%Y-%m-%d " + self.HORA_VALIDEZ),
        else:
            #cuando es despues de las 8 AM, la validez es el dia siguiente
            validez = datetime.now() + timedelta(days=1)
            tvalidez = validez.strftime("%Y-%m-%d") + " " + self.HORA_VALIDEZ

        if cart_id:
            pedido = PedidoModel.objects.filter(id=cart_id).get()
        else:
            pedido = PedidoModel.objects.create(
                idestablecimiento=1,
                iduser=11,
                tipo="W",
                subtipo="A",
                femision=datetime.now().strftime("%Y-%m-%d"),
                idcliente=cliente.id,
                cliente=cliente.nombres,
                tvalidez=tvalidez,
                tentrega=None,
                peso=None,
                importe=0,
                importeini=0,
                estado=1
            )

        detalles = []
        for item in items:
            producto = ProductoModel.objects.filter(id=item["id"]).get()

            pedido_detalle, _ = PedidoDetalleModel.objects.get_or_create(
                idpedido=pedido.id,
                idproducto=producto.id,
                factor=producto.factor,
                estado=1,  #si el usuario tiene un pedido_Detalle con estado 0, se tomara como otro producto, esto por el optimizadoronline
                defaults={
                    "descripcion": producto.titulo,
                    "idestablecimiento": 1,
                    "unidad": producto.umedidav,
                    "dscto": 0
                }
            )

            cantidad = int(pedido_detalle.cantidad) if pedido_detalle.cantidad else 0
            cantidad += int(item["quantity"])

            pedido_detalle.cantidad = cantidad
            #pedido_detalle.factor = 1

            #logica de precio pack
            if producto.factorb != 0 and cantidad >= producto.factorb:
                precio = float(producto.precio_paquete) / producto.factorb

                pedido_detalle.precio = precio
                pedido_detalle.importe = precio * cantidad
            else:
                pedido_detalle.precio = producto.precio
                pedido_detalle.importe = float(producto.precio) * cantidad

            pedido_detalle.save()

            serializer = PedidoDetalleSerializer(instance=pedido_detalle, many=False)
            detalles.append(serializer.data)

        pedido_detalle = PedidoDetalleModel.objects.filter(idpedido=pedido.id).all()

        item_count = 0
        total_price = 0
        for detalle in pedido_detalle:
            item_count += detalle.cantidad
            total_price += detalle.importe

        pedido.importe = total_price
        pedido.importeini = total_price
        pedido.save()

        return {
            "token": pedido.id,
            "cart": {
                "item_count": item_count,
                "total_price": total_price
            },
            "items": detalles
        }

    def change(self, cart_id, cart_line_id, quantity, customer_id=None):
        pedido = PedidoModel.objects.filter(id=cart_id).get()
        cantidad = int(quantity)

        pedido_detalle = PedidoDetalleModel.objects.filter(idpedido=pedido.id, id=cart_line_id, factor=1, estado=1).first() # el estado 1, para diferencia de los productos del optimizadoronline, que tienen estado 0
        #el estado = 1, nos sirve tambien, por si alguien modifica mediante html, la cantidad de un pedido_Detalle que tiene estado 0, y asi no se modifica el producto del optimizadoronline

        if pedido_detalle:
            if cantidad <= 0:
                pedido_detalle.delete()
            else:
                producto = ProductoModel.objects.filter(id=pedido_detalle.idproducto).first()

                pedido_detalle.cantidad = cantidad
                pedido_detalle.factor = producto.factor
                pedido_detalle.estado = 1

                #logica de precio pack
                if producto.factorb != 0 and cantidad >= producto.factorb:
                    precio = producto.precio_paquete / producto.factorb

                    pedido_detalle.precio = precio
                    pedido_detalle.importe = precio * cantidad
                else:
                    pedido_detalle.precio = producto.precio
                    pedido_detalle.importe = producto.precio * cantidad

                pedido_detalle.save()

        #update importe and importeini
        pedido_detalles = PedidoDetalleModel.objects.filter(idpedido=pedido.id).all()

        item_count = 0
        total_price = 0
        for detalle in pedido_detalles:
            item_count += detalle.cantidad
            total_price += detalle.importe

        pedido.importe = total_price
        pedido.importeini = total_price
        pedido.save()

        return self.retrieve(id=cart_id)

    def assign(self, cart_id, customer, billing):
        data = {}

        try:
            if cart_id and customer and billing:
                pedido = PedidoModel.objects.filter(id=cart_id).get()

                if not pedido:
                    return data

                comprobante = { "name": "VERIFICAR DOCUMENTO INGRESADO (" + customer["first_name"] + ")" }
                comprador = (customer["first_name"] + " " + customer["last_name"]).upper()

                if (int(billing["type"]) == self.RUC_ID) and billing["number"] and len(billing["number"]) == 11:
                    dataruc = RUC(billing["number"])
                    if dataruc:
                        comprobante = dataruc
                else:
                    comprobante.update({ "name": comprador })

                nombres = comprobante.get("name")

                cliente ,_= ClienteModel.objects.update_or_create(
                    nombres=nombres,
                    email=customer["email"],
                    telefono=customer["phone"],
                    tdocumento=billing["type"],
                    documento=billing["number"],
                    defaults={
                        'fregistro': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                )
                pedido.idcliente=cliente.id
                pedido.cliente=nombres
                pedido.tipo = "W"
                pedido.subtipo = "A"
                pedido.save()

                #actulizo el estado de los pedidos_detalles
                PedidoDetalleModel.objects.filter(idpedido=pedido.id).update(estado=1)

                serializer = ClienteSerializer(instance=cliente, many=False)

                data.update(self.retrieve(id=cart_id))
                data["cliente"] = serializer.data

            return data
        except Exception as e:
            print("ERROR: ", e)
            return data

    def cancel(self, cart_id, customer_id=None):
        pedido = PedidoModel.objects.filter(id=cart_id).first()

        if pedido.idcliente != cliente.id:
            return {}

        pedido.estado = 3
        pedido.subtipo = "A"
        pedido.save()
        return {}

    def confirm(self, cart_id, customer_id=None):
        pedido = PedidoModel.objects.filter(id=cart_id).first()

        exists = False
        if customer_id:
            customer = CustomerModel.objects.filter(id=customer_id).values("email", "phone").first()
            exists = ClienteModel.objects.filter(id=pedido.idcliente, email=customer['email'], telefono=customer['phone']).exists()

            if exists:
                pedido.estado = 1
                pedido.subtipo = None
                pedido.save()

                return self.retrieve(id=cart_id)

        return {}


    TABLERO = 26 #categoria
    TAPACANTO = 2 #subcategoria
    PORCIENTO_ADICIONAL = 1.1
    INSTALACION_TAPACANTO_GRUESO = "tapacangogrueso3mm" # INSTALACIÓN DE TAPACANTO  GRUESO 3MM
    INSTALACION_TAPACANTO_DELGADO = "tapacantodelgado" # INSTALACIÓN DE TAPACANTO  DELGADO 0.45MM
    SERVICIO_CORTE = "serviciocorte" #SERVICIO DE CORTE

    PEDIDO_PENDIENTE = 9
    PEDIDO_DISPONIBLE = 1

    SUBTIPO_ABANDONADO = "A"
    TIPO_WEB = "W"

    ALGORITHM_JWT = 'HS256'

    def optimizer_add(self, customer_id, idproducto, cantidad, cant_mat, pedido_id=None):
        try:

            if idproducto == "LastProduct":
                return None

            ##logging.basicConfig(filename= os.environ.get('BASE_CDN_PATH') + '/debug.log', encoding='utf-8', level=logging.DEBUG)
            cliente, customer = CustomerModel.objects.cliente(customer_id=customer_id, create=True)

            observaciones = ''

            #reviso que un no sea las 8 AM
            if datetime.now().hour < self.HORA_VALIDEZ_INT:
                tvalidez = datetime.now().strftime("%Y-%m-%d " + self.HORA_VALIDEZ)
            else:
                #cuando es despues de las 8 AM, la validez es el dia siguiente
                validez = datetime.now() + timedelta(days=1)
                tvalidez = validez.strftime("%Y-%m-%d") + " " + self.HORA_VALIDEZ

            pedido = None
            last_pedido = PedidoModel.objects.filter(idcliente=cliente.id, estado=self.PEDIDO_DISPONIBLE, tipo=self.TIPO_WEB, subtipo=self.SUBTIPO_ABANDONADO).order_by('-id').first()

            if last_pedido:
                ##logging.info('ENTRO LAST_PEDIDO ' + str(last_pedido.id))

                #verifico que fregistro este en el rango
                if last_pedido.fregistro:

                    ##logging.info('ENTRO fregistro ')

                    seconds = (datetime.now() - last_pedido.fregistro.replace(tzinfo=None)).seconds
                    ##logging.info('SEGUNDOS: ' + str(seconds))

                    #espera para unir pedido
                    if seconds < 60:
                        last_pedido.estado = self.PEDIDO_PENDIENTE
                        last_pedido.save()
                        pedido = last_pedido

            if not pedido:
                pedido = PedidoModel.objects.filter(idcliente=cliente.id, estado=self.PEDIDO_PENDIENTE, tipo=self.TIPO_WEB, subtipo=self.SUBTIPO_ABANDONADO).first()

            if not pedido:
                fregistro = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                pedido = PedidoModel.objects.create(
                    idestablecimiento=1,
                    iduser=11,
                    femision=datetime.now().strftime("%Y-%m-%d"),
                    idcliente=cliente.id,
                    cliente=cliente.nombres.upper(),
                    tvalidez=tvalidez,
                    tentrega=None,
                    peso=None,
                    importe=0,
                    importeini=0,
                    estado=self.PEDIDO_PENDIENTE,
                    tipo=self.TIPO_WEB,
                    subtipo=self.SUBTIPO_ABANDONADO,
                    archivo='',
                    fregistro=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    observaciones=''
                )

            order = None
            if pedido:
                order = OrderModel.objects.filter(quotation=pedido.id).order_by('-id').first()
                if not order:
                    order = OrderModel.objects.create(quotation=pedido.id, send=False)

            if idproducto == "M2_CORTADOS":
                pedido.estado = self.PEDIDO_DISPONIBLE #Pedido que se mostrara en carrito # abandonado, habilitado

                token = jwt.encode({ "customer_id": customer_id }, settings.SECRET_KEY, algorithm=self.ALGORITHM_JWT)
                optionline_url = os.environ.get('OPTIONLINE_URL')
                observaciones = f'<a target="_blank" rel="{ customer_id }" href="{ optionline_url }empresa/savec/opti?access_token={ token }&id_pedido={ pedido_id }">{ pedido_id }</a>,'
                pedido.observaciones = "\n".join(filter(None, [pedido.observaciones, observaciones]))

                #archivo = os.environ.get('BASE_DOMAIN_API') + "files/planos/"+ str(pedido_id) + "_.pdf"
                archivo = f"https://core.savec.pe/api/document/pdf/{str(pedido_id)}"
                etiquetas = os.environ.get('OPTIONLINE_FILES_URL') + "planos/l_" + str(pedido_id) + "_.pdf"
                pedido.archivo = ','.join(filter(None, [pedido.archivo, archivo, etiquetas]))

                pedido.save()

                if order:
                    order.optimizations.append(pedido_id)
                    order.save()

                    SlackQueue.delay.send([{
                        "type": "rich_text",
                        "elements": [
                            {
                                "type": "rich_text_section",
                                "elements": [
                                    {
                                        "type": "text",
                                        "text": f"Optimización de lepton con número #{pedido_id}\n"
                                    }
                                ]
                            },
                            {
                                "type": "rich_text_list",
                                "style": "bullet",
                                "elements": [
                                    {
                                        "type": "rich_text_section",
                                        "elements": [
                                            {
                                                "type": "text",
                                                "text": "Optimización: "
                                            },
                                            {
                                                "type": "link",
                                                "url": f"{optionline_url}empresa/savec/opti?access_token={token}&id_pedido={ pedido_id }",
                                                "text": f"{pedido_id}"
                                            }
                                        ]
                                    },
                                    {
                                        "type": "rich_text_section",
                                        "elements": [
                                            {
                                                "type": "text",
                                                "text": "Plano: "
                                            },
                                            {
                                                "type": "link",
                                                "url": f"{os.environ.get('BASE_DOMAIN_API')}files/planos/{pedido_id}_.pdf",
                                                "text": f"{pedido_id}_.pdf"
                                            }
                                        ]
                                    },
                                    {
                                        "type": "rich_text_section",
                                        "elements": [
                                            {
                                                "type": "text",
                                                "text": "Etiquetas: "
                                            },
                                            {
                                                "type": "link",
                                                "url": f"{os.environ.get('BASE_DOMAIN_API')}planos/l_{pedido_id}_.pdf",
                                                "url": f"{os.environ.get('OPTIONLINE_FILES_URL')}planos/l_{pedido_id}_.pdf",
                                                "text": f"l_{pedido_id}_.pdf"
                                            }
                                        ]
                                    },
                                    {
                                        "type": "rich_text_section",
                                        "elements": [
                                            {
                                                "type": "text",
                                                "text": "CSV: "
                                            },
                                            {
                                                "type": "link",
                                                "url": f"{os.environ.get('OPTIONLINE_FILES_URL')}planos/{pedido_id}_.csv",
                                                "text": f"{pedido_id}_.csv"
                                            }
                                        ]
                                    },
                                    {
                                        "type": "rich_text_section",
                                        "elements": [
                                            {
                                                "type": "text",
                                                "text": "XLSX: "
                                            },
                                            {
                                                "type": "link",
                                                "url": f"{os.environ.get('OPTIONLINE_FILES_URL')}planos/{pedido_id}_.xlsx",
                                                "text": f"{pedido_id}_.xlsx"
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    }])


                async_task("cart.queues.description.sleepy", {"optimizacion_id": pedido_id, "pedido_id":pedido.id, "customer_phone": customer.phone, "customer_id": customer.id}, hook="cart.queues.description.hook")

                return None

            producto = ProductoModel.objects.filter(id=idproducto).get()

            #identifico si es tablero o tapacanto
            if producto.idcategoria == self.TABLERO:
                #VERIFICAR SI PERMITE UN CUARTO, MEDIO TABLERO O TABLERO ENTERO
                quantity = float(cantidad) #1.25

                if quantity.is_integer():
                    cantidad = quantity
                elif quantity % 0.5 == 0 and producto.medio:
                    cantidad = quantity
                elif quantity % 0.25 == 0 and producto.cuarto:
                    cantidad = quantity
                elif quantity % 0.25 == 0 and producto.medio:
                    cantidad = math.ceil(quantity * 2) / 2
                else:
                    #tablero entero
                    cantidad = math.ceil(quantity)

                if not "MEDELACK" in producto.titulo:
                    #agrego el servicio de CORTE

                    #AGREGAR CORTE
                    corte = ProductoModel.objects.filter(clave=self.SERVICIO_CORTE).first()

                    cantidad_corte = float(cantidad)
                    precio = corte.precio
                    discounted_products = ["T. MELAMINA BLANCO 2.44X2.15 15MM", "T. MELAMINA BLANCO 2.44X2.15 18MM"]
                    if any(discounted_product in producto.titulo for discounted_product in discounted_products):
                        precio = corte.precio / 2  # Descuento del 50%
                    importe = (precio * decimal.Decimal(cantidad_corte))

                    done = PedidoDetalleModel.objects.create(
                        idpedido=pedido.id,
                        idproducto=corte.id,
                        idestablecimiento=1,
                        factor=corte.factor,
                        estado=0,
                        descripcion=corte.titulo + "[#" + str(pedido_id) + "]",
                        unidad=corte.umedidav,
                        dscto=0,
                        cantidad=cantidad_corte,
                        precio=precio,
                        importe=importe
                    )

            elif producto.idsubcategoria == self.TAPACANTO:
                #aumento el 10% a la cantidad y redondeo al maximo superior
                #cantidad = cantidad#math.ceil(cantidad * self.PORCIENTO_ADICIONAL)
                #asumimos que ya no viene con el 10% por eso lo comentamos

                #check if contain "GRUESO" in description
                if "GRUESO" in producto.descripcion:
                    instalacion = ProductoModel.objects.filter(clave=self.INSTALACION_TAPACANTO_GRUESO).first()
                else:
                    instalacion = ProductoModel.objects.filter(clave=self.INSTALACION_TAPACANTO_DELGADO).first()

                #agrego el servicio de INSTALACION
                pedido_instalacion = PedidoDetalleModel.objects.create(
                    idpedido=pedido.id,
                    idproducto=instalacion.id,
                    idestablecimiento=1,
                    factor=instalacion.factor,
                    estado=0,
                    descripcion=instalacion.titulo + "[#" + str(pedido_id) + "]",
                    unidad=instalacion.umedidav,
                    dscto=0
                )

                #cantidad_instalacion = float(pedido_instalacion.cantidad) if pedido_instalacion.cantidad else 0
                cantidad_instalacion = float(cantidad)
                pedido_instalacion.cantidad= cantidad_instalacion
                #pedido_instalacion.factor = 0
                pedido_instalacion.estado = 0 #lo usaremos para deshabilitar la modificacion de cantidad
                pedido_instalacion.precio= instalacion.precio
                pedido_instalacion.importe= (instalacion.precio * decimal.Decimal(cantidad_instalacion))
                pedido_instalacion.save()

            done = PedidoDetalleModel.objects.create(
                idpedido=pedido.id,
                idproducto=idproducto,
                idestablecimiento=1,
                factor=1,
                estado=0, #lo usaremos para deshabilitar la modificacion de cantidad
                descripcion=producto.titulo + "[#" + str(pedido_id) +"]",
                unidad=producto.umedidav,
                dscto=0,
                cantidad=float(cantidad),
                precio=producto.precio,
                importe=(producto.precio * decimal.Decimal(float(cantidad)))
            )

            #OBTENGO toda la lista de detalles
            pedido_detalle = PedidoDetalleModel.objects.filter(idpedido=pedido.id).all()

            total_price = 0
            for detalle in pedido_detalle:
                total_price += detalle.importe

            pedido.importe = total_price
            pedido.importeini = total_price
            pedido.save()

            SlackQueue.delay.send([{
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"Cotización de *{cliente.nombres}*"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": f"COT-{pedido.id}"
                    },
                    "url": f"http://sistema.savec.pe/pedido/pdfpedido/{pedido.id}",
                    "action_id": "button-action"
                }
            }])

            return pedido.id
        
        except Exception as e:
            SlackQueue.delay.send([{
                "type": "rich_text",
                "elements": [
                    {
                        "type": "rich_text_section",
                        "elements": [
                            {
                                "type": "text",
                                "text": f"{e}\n"
                            }
                        ]
                    }
                ]
            }])




    def cotizaciones(self, customer_id):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:00")
        customer = CustomerModel.objects.filter(id=customer_id).values("email", "phone").first()

        if customer:

            #obtengo clientes
            clientes = ClienteModel.objects.filter(Q(email=customer["email"]) & Q(telefono=customer["phone"]) & ~Q(documento__contains="#")).values("id").all()
            #obtengo pedidos
            pedidos = PedidoModel.objects.filter(idcliente__in=clientes, estado=1, tvalidez__gte=now).all()
            serializers = PedidoSerializer(pedidos, many=True)
            return serializers.data
        else:
            return []

class PedidoModel(models.Model):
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
    objects = PedidoManager()

    class Meta:
        managed = False
        db_table = 'pedido'

class PedidoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PedidoModel
        fields = '__all__'

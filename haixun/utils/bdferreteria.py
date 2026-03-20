from sale.models.bdferreteria import Cliente as ClienteModel
from sale.models.bdferreteria import Pedido as PedidoModel
from sale.models.bdferreteria import Producto as ProductoModel
from sale.models.bdferreteria import PedidoDetalle as PedidoDetalleModel
from datetime import datetime, timedelta
import decimal
import re
from haixun.models.batch import Batch as BatchModel
from haixun.models.batch import Optsolution as OptSolutionModel

# from haixun.models.batch import Pmproduceinfo as PmproduceinfoModel
from haixun.models.batch import Inputpminfo as InputpminfoModel

from api.utils import edgebanding as EdgebandingUtil
from baropt.utils.batch import BatchUtil
import math
import shutil
from django.db.models import F
from baropt.models.batch import Batch as BaroptBatchModel
from baropt.models.batch import Optsolution as BaroptOptsolutionModel

# from baropt.models.batch import Pmproduceinfo as BaroptPmproduceinfoModel
from baropt.models.batch import Inputpminfo as BaroptInputpminfoModel

from project.models.project import Project as ProjectModel


class BDFerreteriaUtil:

    def extract_quantity(source):
        if not source:
            return 0

        match = re.search(r"\[(\d+)\s*[xX]", source)
        if match:
            return int(match.group(1))

        return 0

    def pedido(project_id, optimization, raw=None):

        RUC_ID = 6
        DNI_ID = 1
        VENDEDOR_WEB = 11
        CLIENTE_WEB = 32
        HORA_VALIDEZ = "08:00:00"
        HORA_VALIDEZ_INT = 8
        ESTABLECIMIENTO_PRINCIPAL = 1

        TABLERO = 26  # categoria
        TAPACANTO = 2  # subcategoria
        PORCIENTO_ADICIONAL = 1.1
        INSTALACION_TAPACANTO_GRUESO = (
            "tapacangogrueso3mm"  # INSTALACIÓN DE TAPACANTO  GRUESO 3MM
        )
        INSTALACION_TAPACANTO_DELGADO = (
            "tapacantodelgado"  # INSTALACIÓN DE TAPACANTO  DELGADO 0.45MM
        )
        SERVICIO_CORTE = "serviciocorte"  # SERVICIO DE CORTE

        PEDIDO_PENDIENTE = 9
        PEDIDO_DISPONIBLE = 1

        SUBTIPO_ABANDONADO = "A"
        TIPO_WEB = "W"

        DESPERDICIO_CANTOS = 1.10

        # los valores son los id de produtos
        AUTO_THICKNESS_MAP = {"1": "260", "2": "260", "3": "260", "4": "469"}
        MANUAL_THICKNESS_MAP = {"1": "1212", "2": "1212", "3": "1212", "4": "1211"}

        try:
            #cliente = (
            #    ClienteModel.objects.using("ferretero").filter(id=CLIENTE_WEB).first()
            #)
            project = ProjectModel.objects.filter(id=project_id).first()
            panels = project.panels.all()

            # reviso que un no sea las 8 AM
            if datetime.now().hour < HORA_VALIDEZ_INT:
                tvalidez = datetime.now().strftime("%Y-%m-%d " + HORA_VALIDEZ)
            else:
                # cuando es despues de las 8 AM, la validez es el dia siguiente
                validez = datetime.now() + timedelta(days=1)
                tvalidez = validez.strftime("%Y-%m-%d") + " " + HORA_VALIDEZ

            # TODO: Falta como identificar el pedido
            pedido = PedidoModel.objects.using("ferretero").create(
                iduser=VENDEDOR_WEB,
                idcliente=CLIENTE_WEB,
                idestablecimiento=ESTABLECIMIENTO_PRINCIPAL,
                proyecto=project.name or f"Proyecto {project.id}",
                proyecto_id=f"{optimization.id}-{project_id}",
                femision=datetime.now().strftime("%Y-%m-%d"),
                cliente="CLIENTES WEB",
                tvalidez=tvalidez,
                tentrega=None,
                peso=None,
                importe=0,
                importeini=0,
                estado=PEDIDO_PENDIENTE,
                tipo=TIPO_WEB,
                subtipo=SUBTIPO_ABANDONADO,
                archivo="",
                fregistro=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                observaciones="",
            )

            try:

                if raw is not None:
                    BatchUtil.create(project, optimization, raw)
                else:
                    BatchUtil.clone(optimization.id)

                # CONSULTO DIRECTAMENTE LA BD
                batch = (
                    BaroptBatchModel.objects.using("default")
                    .filter(batchremark=f"OPT{optimization.id}")
                    .first()
                )

                optsolution = (
                    BaroptOptsolutionModel.objects.using("default")
                    .filter(batchid=batch.id)
                    .all()
                )
                # inputpminfo = BaroptInputpminfoModel.objects.using('default').filter(batchid=batch.id).exclude(name__exact='').all()

                if raw is None:
                    BatchUtil.clean(optimization.id)

            except Exception as e:
                # INICIO CONSULTA BATCH HAIXUN
                batch = (
                    BatchModel.objects.using("batch")
                    .filter(batchremark=f"OPT{optimization.id}")
                    .first()
                )

                if not batch:
                    raise Exception("Batch no encontrado para la optimización")

                optsolution = (
                    OptSolutionModel.objects.using("batch")
                    .filter(batchid=batch.id)
                    .all()
                )
                # inputpminfo = InputpminfoModel.objects.using('batch').filter(batchid=batch.id).exclude(name__exact='').all()

            # Agrupar por color y sumar cantidades
            tableros = {}

            for opt in optsolution:
                identifier = opt.originmatcolor

                # Convertir userate a float removiendo el símbolo de porcentaje
                use_rate_str = str(opt.userate).replace("%", "")
                use_rate = float(use_rate_str)

                if identifier not in tableros:
                    tableros[identifier] = []
                tableros[identifier].append(use_rate)

            # FINAL CONSULTA BATCH HAIXUN

            # Procesar cada color y su cantidad total
            for identifier, use_rates in tableros.items():

                # AGREGO TABLERO POR COLOR
                producto = (
                    ProductoModel.objects.using("ferretero")
                    .filter(clave=identifier, estado=1)
                    .first()
                )

                if not producto:
                    continue

                # Aplicar lógica de cantidad a cada use_rate considerando permisos del producto
                cantidad = 0
                for use_rate in use_rates:
                    if use_rate > 40.0:
                        # use_rate > 40% → tablero completo
                        cant = 1.0
                    elif use_rate > 25.0 and producto.medio == 1:
                        # use_rate entre 25% y 40% Y medio habilitado → medio tablero
                        cant = 0.5
                    elif use_rate <= 25.0 and producto.cuarto == 1:
                        # use_rate entre 0% y 25% Y cuarto habilitado → cuarto tablero
                        cant = 0.25
                    else:
                        # Si no cumple las condiciones anteriores, usar tablero completo
                        cant = 1.0

                    cantidad += cant

                done = PedidoDetalleModel.objects.using("ferretero").create(
                    idpedido=pedido.id,
                    idproducto=producto.id,
                    idestablecimiento=ESTABLECIMIENTO_PRINCIPAL,
                    factor=1,
                    estado=0,  # lo usaremos para deshabilitar la modificacion de cantidad
                    descripcion=producto.descripcion + "[#" + str(identifier) + "]",
                    unidad=producto.umedidav,
                    dscto=0,
                    cantidad=float(cantidad),
                    precio=producto.pventa,
                    importe=(producto.pventa * decimal.Decimal(float(cantidad))),
                )

                # AGREGAR CORTE
                if "FOLIO" in producto.descripcion.upper():
                    continue

                corte = (
                    ProductoModel.objects.using("ferretero")
                    .filter(clave=SERVICIO_CORTE, estado=1)
                    .first()
                )

                precio = corte.pventa
                discounted_products = [
                    "T. MELAMINA BLANCO 2.44X2.15 15MM",
                    "T. MELAMINA BLANCO 2.44X2.15 18MM",
                ]
                # producto = ProductoModel.objects.filter(id=identifier).get()
                if any(
                    discounted_product in producto.descripcion
                    for discounted_product in discounted_products
                ):
                    precio = corte.pventa / 2  # Descuento del 50%

                done = PedidoDetalleModel.objects.using("ferretero").create(
                    idpedido=pedido.id,
                    idproducto=corte.id,
                    idestablecimiento=ESTABLECIMIENTO_PRINCIPAL,
                    factor=corte.factor,
                    estado=1,
                    descripcion=corte.descripcion + "[#" + str(identifier) + "]",
                    unidad=corte.umedidav,
                    dscto=0,
                    cantidad=float(cantidad),
                    precio=precio,
                    importe=(precio * decimal.Decimal(float(cantidad))),
                )

            # Procesar tapacantos
            instalaciones_pendientes = {}
            cantos_pendientes = {}

            edgebandings = EdgebandingUtil(panels)
            for material_id, cantos in edgebandings.items():
                for canto_id, tipos in cantos.items():
                    if canto_id != "0":  # Excluir canto_id "0"
                        mm_manual = tipos.get("manual", 0)
                        mm_auto = tipos.get("auto", 0)
                        mm_total = mm_manual + mm_auto

                        if mm_total > 0:
                            canto = (
                                ProductoModel.objects.using("ferretero")
                                .filter(id=canto_id, estado=1)
                                .first()
                            )
                            if canto:
                                # Acumular cantos
                                if canto_id not in cantos_pendientes:
                                    cantos_pendientes[canto_id] = {
                                        "producto": canto,
                                        "mm_total": 0,
                                        "material_id": material_id,
                                    }

                                cantos_pendientes[canto_id]["mm_total"] += mm_total

                                # Acumular instalaciones por tipo
                                grosor = canto.canto

                                # Procesar instalación manual
                                if mm_manual > 0:
                                    instalacion_manual_id = MANUAL_THICKNESS_MAP.get(
                                        grosor, "1212"
                                    )
                                    instalacion_manual = (
                                        ProductoModel.objects.using("ferretero")
                                        .filter(id=instalacion_manual_id, estado=1)
                                        .first()
                                    )
                                    if instalacion_manual:
                                        if (
                                            instalacion_manual_id
                                            not in instalaciones_pendientes
                                        ):
                                            instalaciones_pendientes[
                                                instalacion_manual_id
                                            ] = {
                                                "tipo": "manual",
                                                "producto": instalacion_manual,
                                                "mm_total": 0,
                                                "material_id": material_id,
                                            }
                                        instalaciones_pendientes[instalacion_manual_id][
                                            "mm_total"
                                        ] += mm_manual

                                # Procesar instalación auto
                                if mm_auto > 0:
                                    instalacion_auto_id = AUTO_THICKNESS_MAP.get(
                                        grosor, "260"
                                    )
                                    instalacion_auto = (
                                        ProductoModel.objects.using("ferretero")
                                        .filter(id=instalacion_auto_id, estado=1)
                                        .first()
                                    )
                                    if instalacion_auto:
                                        if (
                                            instalacion_auto_id
                                            not in instalaciones_pendientes
                                        ):
                                            instalaciones_pendientes[
                                                instalacion_auto_id
                                            ] = {
                                                "tipo": "auto",
                                                "producto": instalacion_auto,
                                                "mm_total": 0,
                                                "material_id": material_id,
                                            }
                                        instalaciones_pendientes[instalacion_auto_id][
                                            "mm_total"
                                        ] += mm_auto

            # Crear cantos acumulados / tapacantos
            for canto_id, data in cantos_pendientes.items():
                canto = data["producto"]
                mm_total = data["mm_total"]
                material_id = data["material_id"]

                mm_con_desperdicio = mm_total * DESPERDICIO_CANTOS
                metros = round(math.ceil(mm_con_desperdicio / 1000.0), 2)

                done = PedidoDetalleModel.objects.using("ferretero").create(
                    idpedido=pedido.id,
                    idproducto=canto.id,
                    idestablecimiento=ESTABLECIMIENTO_PRINCIPAL,
                    factor=canto.factor,
                    estado=1,
                    descripcion=canto.descripcion + "[#" + str(material_id) + "]",
                    unidad=canto.umedidav,
                    dscto=0,
                    cantidad=float(metros),
                    precio=canto.pventa,
                    importe=(canto.pventa * decimal.Decimal(float(metros))),
                )

            # Crear instalaciones acumuladas
            for instalacion_id, data in instalaciones_pendientes.items():
                instalacion = data["producto"]
                mm_total = data["mm_total"]
                material_id = data["material_id"]

                mm_con_desperdicio = mm_total * DESPERDICIO_CANTOS
                metros = round(math.ceil(mm_con_desperdicio / 1000.0), 2)

                done = PedidoDetalleModel.objects.using("ferretero").create(
                    idpedido=pedido.id,
                    idproducto=instalacion.id,
                    idestablecimiento=ESTABLECIMIENTO_PRINCIPAL,
                    factor=instalacion.factor,
                    estado=0,
                    descripcion=instalacion.descripcion, #+ " [#" + str(material_id) + "]",
                    unidad=instalacion.umedidav,
                    dscto=0,
                    cantidad=float(metros),
                    precio=instalacion.pventa,
                    importe=(instalacion.pventa * decimal.Decimal(float(metros))),
                )

            # Obtengo codigos (esto es temporal)
            # QUE HORRIBLE FUE HACER ESTO
            servicios = {}
            services_variants = [
                ("corteespeciald", "CORTEESPECIALD"),
                ("corteespecialg", "CORTEESPECIALG"),
                ("c45jaladord", "C45JALADORD"),
                ("c45jalador", "C45JALADOR"),
                ("huecobisagra", "HUECO BISAGRA"),
                ("huecobisagra", "HUECOBISAGRA"),
                ("corteespecial", "CORTE ESPECIAL"),
                ("corteespecial", "CORTEESPECIAL"),
                ("engrosado", "ENGROSADO"),
                ("corte45", "CORTE 45"),
                ("c45union", "C45UNION"),
                ("corte45", "CORTE45"),
                ("cantod", "CANTOD"),
                ("cantog", "CANTOG"),
                ("canal", "RANURA"),
                ("canal", "CANAL"),
            ]

            for panel in panels:
                material_id = panel.material
                description = (panel.description or "").upper()
                quantity = panel.quantity or 1

                if material_id not in servicios:
                    servicios[material_id] = {}

                name = description
                used_services = set()

                for key, service_variant in services_variants:
                    if key not in used_services and service_variant in name:
                        count = name.count(service_variant)
                        if count > 0:
                            incremento = count * quantity
                            servicios[material_id].setdefault(key, 0)
                            servicios[material_id][key] += incremento
                            used_services.add(key)
                            # remover todas las ocurrencias encontradas
                            name = name.replace(service_variant, "")

            # Insertar servicios en la base de datos
            for material_id, services_dict in servicios.items():
                for servicio_key, cantidad in services_dict.items():
                    producto = (
                        ProductoModel.objects.using("ferretero")
                        .filter(clave=servicio_key, estado=1)
                        .first()
                    )

                    if not producto:
                        continue

                    servicio_id = producto.id
                    titulo = producto.descripcion
                    umedidav = producto.umedidav
                    precio = producto.pventa
                    factor = producto.factor

                    detalle_adicional, created = PedidoDetalleModel.objects.using(
                        "ferretero"
                    ).get_or_create(
                        idpedido=pedido.id,
                        idproducto=servicio_id,
                        defaults={
                            "idestablecimiento": ESTABLECIMIENTO_PRINCIPAL,
                            "factor": factor,
                            "descripcion": titulo, #+ " [#" + str(material_id) + "]",
                            "unidad": umedidav,
                            "estado": 0,
                            "dscto": 0,
                            "cantidad": 0,
                            "precio": float(precio),
                            "importe": 0,
                        },
                    )

                    if created:
                        detalle_adicional.cantidad = cantidad
                        detalle_adicional.importe = precio * decimal.Decimal(cantidad)
                    else:
                        detalle_adicional.cantidad = F("cantidad") + cantidad
                        detalle_adicional.importe = F("importe") + (
                            precio * decimal.Decimal(cantidad)
                        )

                    detalle_adicional.save()

            # FIN DE SERVICIOS ADICIONALES

            # OBTENGO toda la lista de detalles
            pedido_detalle = (
                PedidoDetalleModel.objects.using("ferretero")
                .filter(idpedido=pedido.id)
                .all()
            )

            total_price = 0
            for detalle in pedido_detalle:
                total_price += detalle.importe

            pedido.importe = total_price
            pedido.importeini = total_price
            pedido.estado = PEDIDO_DISPONIBLE

            # Agregar archivos adjuntos
            file = []
            #file.append(
            #    f"https://optimizer.savec.pe/static/optimization/{optimization.id}/{project_id}.pdf?v={datetime.now().timestamp()}"
            #)
            # file.append(f"https://optimizer.savec.pe/static/projects/{project_id}/{project_id}_edges.pdf?v={datetime.now().timestamp()}")
            file.append(
                f"https://optimizer.savec.pe/conformity/{optimization.id}/{project_id}.pdf?v={datetime.now().timestamp()}"
            )
            file.append(
                f"https://optimizer.savec.pe/static/optimization/{optimization.id}/{project_id}.xml?v={datetime.now().timestamp()}"
            )
            file.append(f"https://optimiza.savec.pe/project/{project_id}/")

            pedido.archivo = ",".join(file)

            pedido.save()

            return {"id": pedido.id, "status": "success"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

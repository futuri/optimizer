import uuid
import json
import re
from collections import defaultdict
from baropt.models.batch import Batch as BatchModel, Outrecs as OutrecsModel
from sale.models.bdferreteria import Producto as ProductoModel
from project.models.panel import Panel as PanelModel
from project.utils.panel import cache_set, cache_get


class BoardUtil:
    """Utilidad para obtener y procesar datos de tableros y paneles en conformidad"""

    @staticmethod
    def fetch_optimizer_boards(optimization_id):
        """Obtiene tableros del API optimizer y agrupa outrecs por tablero"""
        batch = BatchModel.objects.using('default').filter(batchremark=f"OPT{optimization_id}").first()
        if not batch:
            return {}

        outrecs = OutrecsModel.objects.using('default').filter(batchid=batch.id)
        boards_by_paiyno = defaultdict(list)

        for outrec in outrecs:
            paiyno = int(outrec.paiyno) or 0
            boards_by_paiyno[paiyno].append(outrec)

        return dict(sorted(boards_by_paiyno.items()))

    @staticmethod
    def get_board_product_info(clave):
        """Obtiene información del tablero desde caché o ProductoModel usando color como id o clave"""
        cache_key = f"get_board_product_info:{clave}"

        cached_product = cache_get(cache_key)

        try:
            if cached_product is not None:
                product = cached_product
            else:
                product = ProductoModel.objects.using("ferretero").filter(clave=clave, estado=1).first()

            if product:
                cache_set(cache_key, product)
                return {
                    "id": product.clave,
                    "clave": product.clave,
                    "descripcion": product.descripcion,
                    "largo": product.largo,
                    "ancho": product.ancho,
                    "espesor": product.espesor,
                }
            return {}
        except Exception:
            return {}

    @staticmethod
    def get_grouped_panels(project, clave=False):
        """Obtiene paneles agrupados por características - función reutilizable"""
        panels = PanelModel.objects.filter(project=project)

        material_ids = {str(panel.material) for panel in panels if panel.material}
        material_map = {}

        if material_ids:
            materials_hash = hash(frozenset(material_ids))
            cache_key = f"materials_batch:{materials_hash}"

            cached_materials = cache_get(cache_key)

            if cached_materials is None:
                if clave:
                    materials = ProductoModel.objects.using("ferretero").filter(clave__in=material_ids, estado=1)
                    material_map = {str(material.clave): material for material in materials}
                else:
                    materials = ProductoModel.objects.using("ferretero").filter(id__in=material_ids, estado=1)
                    material_map = {str(material.id): material for material in materials}

                cache_set(cache_key, material_map)
            else:
                material_map = cached_materials

        grouped_panels = {}
        for panel in panels:
            key_string = json.dumps(
                {
                    "material": panel.material,
                    "depth": panel.depth,
                    "width": panel.width,
                    "borders": panel.borders if panel.borders else None,
                    "edges": panel.edges if panel.edges else None,
                    "cuts": panel.cuts if panel.cuts else None,
                    "description": panel.description,
                    "key": panel.key
                },
                sort_keys=True,
                default=str,
            )
            key = str(uuid.uuid5(uuid.NAMESPACE_DNS, key_string))
            material_obj = material_map.get(str(panel.material))

            if key not in grouped_panels:
                grouped_panels[key] = {
                    "uuid": key,
                    "material": material_obj,
                    "depth": panel.depth,
                    "width": panel.width,
                    "borders": panel.borders,
                    "edges": panel.edges,
                    "cuts": panel.cuts,
                    "description": panel.description,
                    "quantity": 0,
                    "panels": [],
                    "accepted": False,
                    "key": panel.key
                }
            grouped_panels[key]["quantity"] += panel.quantity
            grouped_panels[key]["panels"].append(panel)

        return grouped_panels, material_map

    @staticmethod
    def extract_panel_key_letter(name):
        """Extrae la letra del identificador final (ej: 'Prueba #A' -> 'A')"""
        if not name:
            return None
        match = re.search(r'#([A-Za-z]+)$', str(name))
        return match.group(1) if match else None

    @staticmethod
    def get_panel_pieces_by_board(outrecs, project_id):
        """Obtiene lista de piezas únicas de un tablero con sus dibujos"""
        pieces_map = {}

        for outrec in outrecs:
            name = outrec.name
            panel_key = BoardUtil.extract_panel_key_letter(name)

            if not panel_key:
                continue

            if panel_key not in pieces_map:
                cache_key = f"panel:{project_id}:{panel_key}"
                panel = cache_get(cache_key)

                if panel is None:
                    panel = PanelModel.objects.filter(key=panel_key, project_id=project_id).first()
                    if panel:
                        cache_set(cache_key, panel)

                cuts = None
                if panel and panel.cuts:
                    cuts = str(panel.cuts).strip()

                pieces_map[panel_key] = {
                    "code": panel_key,
                    "width": outrec.width,
                    "height": outrec.height,
                    "description": panel.description if panel else "",
                    "cuts": cuts,
                    "quantity": 0,
                }

            pieces_map[panel_key]["quantity"] += 1

        return list(pieces_map.values())

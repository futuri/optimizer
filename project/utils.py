import json
import re
import hashlib
from typing import List, Dict, Any, Tuple
from django.http import QueryDict
from django.core.cache import cache
from sale.models.bdferreteria import Producto as ProductoModel


def delete_panel_key(project_id: int) -> None:
    """
    Invalida el caché de claves de paneles para un proyecto específico.
    Esto resetea el contador de claves y elimina todas las claves almacenadas.

    Args:
        project_id: ID del proyecto para el cual invalidar el caché
    """
    keys_cache_key = f"project:{project_id}:panel_keys"
    next_key_key = f"project:{project_id}:next_panel_key"

    cache.delete(keys_cache_key)
    cache.delete(next_key_key)


def generate_panel_key(panel_data: Dict[str, Any], project_id: int) -> str:
    """
    Genera una clave única basada en los datos del panel por proyecto usando Redis.
    Si se proporcionan los mismos datos, siempre se genera la misma clave.
    Las claves se asignan secuencialmente: A, B, C, ..., Z, AA, AB, etc.
    """
    # Crear un diccionario ordenado con los campos que identifican el panel
    panel_identifier = {
        'material': panel_data.get('material', ''),
        'quantity': panel_data.get('quantity'),
        'depth': panel_data.get('depth'),
        'width': panel_data.get('width'),
        'borders': panel_data.get('borders'),
        'edges': panel_data.get('edges'),
        'texture': panel_data.get('texture'),
        'cuts': panel_data.get('cuts', ''),
        'description': str(panel_data.get('description', '')).strip(),
    }

    # Convertir a JSON con ordenamiento consistente para generar el hash
    panel_json = json.dumps(panel_identifier, sort_keys=True, default=str)

    # Generar hash SHA-1 del JSON para obtener un identificador único
    panel_hash = hashlib.sha1(panel_json.encode()).hexdigest()

    # Claves Redis por proyecto
    keys_cache_key = f"project:{project_id}:panel_keys"
    next_key_key = f"project:{project_id}:next_panel_key"

    # Obtener el cache del proyecto
    panel_keys_cache = cache.get(keys_cache_key, {})

    # Verificar si ya existe esta combinación de datos
    if panel_hash in panel_keys_cache:
        return panel_keys_cache[panel_hash]

    # Obtener la siguiente clave (numérica)
    next_key_num = cache.get(next_key_key, 1)

    # Convertir número a letra: 1=A, 2=B, ..., 26=Z, 27=AA, 28=AB, etc.
    letters = ""
    num = next_key_num
    while num > 0:
        num -= 1
        letters = chr(65 + (num % 26)) + letters
        num //= 26
    next_key_letter = letters

    # Asignar nueva clave
    panel_keys_cache[panel_hash] = next_key_letter
    cache.set(keys_cache_key, panel_keys_cache, timeout=1800)
    cache.set(next_key_key, next_key_num + 1, timeout=1800)

    return next_key_letter


def PanelsUtil(request_data: Dict, project_id: int, fallback_material_id: Any = None) -> List[Dict[str, Any]]:
    """
    Procesa los datos del formulario de paneles y los convierte en una lista de diccionarios.
    Los campos vienen indexados como material[0], material[1], etc.

    Args:
        request_data: Datos del formulario
        project_id: ID del proyecto para aislamiento de claves en Redis
        fallback_material_id: ID de material por defecto si no se proporciona
    """
    panels = []

    i = 0
    while f'material[{i}]' in request_data:
        material_value = request_data.get(f'material[{i}]', '')
        quantity_value = request_data.get(f'quantity[{i}]', '')

        if not material_value or not quantity_value:
            i += 1
            continue

        depth_value = request_data.get(f'depth[{i}]', '0')
        width_value = request_data.get(f'width[{i}]', '0')
        borders_value = request_data.get(f'borders[{i}]', '')
        edges_value = request_data.get(f'edges[{i}]', '')
        rotate_value = request_data.get(f'rotate[{i}]', '')
        cuts_value = request_data.get(f'cuts[{i}]', '')
        params_value = request_data.get(f'params[{i}]', '')
        description_value = request_data.get(f'description[{i}]', '')

        # Procesar material: puede venir como JSON string
        tablero = material_value if material_value else None
        material_id = None

        if isinstance(tablero, str) and tablero:
            try:
                tablero = json.loads(tablero)
                material_id = tablero.get('id')
            except (json.JSONDecodeError, ValueError):
                tablero = None

        # Usar fallback si no hay material_id
        if not material_id and fallback_material_id:
            material_id = fallback_material_id

        # Procesar borders como JSON
        borders_data = None
        if borders_value:
            try:
                borders_data = json.loads(borders_value)
            except (json.JSONDecodeError, ValueError):
                borders_data = None

        # Procesar edges como JSON si es válido, sino como string
        edges_data = None
        if edges_value:
            try:
                edges_data = json.loads(edges_value)
            except (json.JSONDecodeError, ValueError):
                edges_data = edges_value

        # Procesar cuts como string
        cuts_data = cuts_value if cuts_value else None

        # Procesar params como JSON si es posible
        params_data = None
        if params_value:
            if isinstance(params_value, (dict, list)):
                params_data = params_value
            else:
                try:
                    params_data = json.loads(params_value)
                except (json.JSONDecodeError, ValueError, TypeError):
                    params_data = params_value

        # Textura - rotate_value es 'on' cuando el checkbox está marcado
        texture = rotate_value != "on"

        panel = {
            'material': str(material_id) if material_id else "blanco18",
            'quantity': int(quantity_value) if quantity_value else 1,
            'depth': int(depth_value) if depth_value else None,
            'width': int(width_value) if width_value else None,
            'borders': borders_data,
            'edges': edges_data,
            'texture': texture,
            'cuts': cuts_data,
            'params': params_data,
            'description': description_value if description_value else ''
        }

        panel['key'] = generate_panel_key(panel, project_id)
        panel['tablero'] = tablero

        panels.append(panel)
        i += 1

    return panels


def PointsUtil(height: float, svg: str) -> List[Dict[str, Any]]:
    """
    Convierte un path SVG a puntos con coordenadas negativas en Y.
    """
    if not svg or svg.strip() == '':
        return []

    # Remover espacios extra y normalizar
    path = svg.strip()

    # Extraer comandos y coordenadas
    # Buscar patrones M, L, A, Z con sus coordenadas
    commands = re.findall(r'[MLAZ]\s*[^MLAZ]*', path, re.IGNORECASE)

    points = []
    startPoint = [0, 0]
    point = []

    for command in commands:
        cmd = command[0].upper()
        coords_str = command[1:].strip()

        if cmd == 'M':  # Move to
            coords = re.findall(r'-?\d+(?:\.\d+)?', coords_str)
            if len(coords) >= 2:
                x, y = float(coords[0]), float(coords[1])
                startPoint = [x, -y]  # Convertir Y a negativo
                point = [startPoint[:]]

        elif cmd == 'L':  # Line to
            coords = re.findall(r'-?\d+(?:\.\d+)?', coords_str)
            if len(coords) >= 2:
                x, y = float(coords[0]), float(coords[1])
                endPoint = [x, -y]  # Convertir Y a negativo

                if point:
                    points.append({
                        "start": startPoint[:],
                        "end": endPoint[:],
                        "arcDirection": 0,
                        "radius": 0,
                        "cutHeight": height
                    })

                startPoint = endPoint[:]
                point.append(startPoint[:])

        elif cmd == 'A':  # Arc to
            coords = re.findall(r'-?\d+(?:\.\d+)?', coords_str)
            if len(coords) >= 7:
                rx, ry, x_axis_rotation, large_arc_flag, sweep_flag, x, y = coords[:7]
                endPoint = [float(x), -float(y)]  # Convertir Y a negativo

                if point:
                    points.append({
                        "start": startPoint[:],
                        "end": endPoint[:],
                        "arcDirection": int(float(sweep_flag)),
                        "radius": float(rx),
                        "cutHeight": height
                    })

                startPoint = endPoint[:]
                point.append(startPoint[:])

        elif cmd == 'Z':  # Close path
            if point and len(point) > 1:
                # Cerrar el path conectando el último punto con el primero
                start = point[0]
                points.append({
                    "start": startPoint[:],
                    "end": start[:],
                    "arcDirection": 0,
                    "radius": 0,
                    "cutHeight": height
                })

    return points




def get_machinings(params: Any) -> Dict[str, List[Dict[str, Any]]]:
    slottings: List[Dict[str, Any]] = []
    holes: List[Dict[str, Any]] = []

    stack: List[Any] = []
    if params is not None:
        stack.append(params)

    while stack:
        node = stack.pop()

        if isinstance(node, dict):
            machining = str(node.get('machining', '')).lower()

            if machining == 'slotting':
                x = float(node.get('x'))
                y = float(node.get('y'))
                width = float(node.get('width'))
                length = float(node.get('length'))
                depth = float(node.get('depth'))
                panel_width = float(node.get('panelWidth'))
                panel_height = float(node.get('panelHeight'))

                if depth > 0:
                    is_horizontal = panel_width < panel_height

                    if is_horizontal:
                        start_x = x
                        start_y = -(y + (length / 2.0))
                        end_x = x + width
                        end_y = start_y
                        _width = length
                    else:
                        start_x = x + (width / 2.0)
                        start_y = -y
                        end_x = start_x
                        end_y = -(y + length)
                        _width = width

                    slottings.append({
                        "positionSide": "1",
                        "slottingStartX": start_x,
                        "slottingStartY": start_y,
                        "slottingStartZ": 0.0,

                        "slottingEndX": end_x,
                        "slottingEndY": end_y,
                        "slottingEndZ": 0.0,

                        "slottingWidth": _width,
                        "slottingDepth": depth,
                        "slottingFlag": "1"
                    })

            elif machining == 'hole':
                x = float(node.get('x'))
                y = float(node.get('y'))
                diameter = float(node.get('diameter'))
                depth = float(node.get('depth'))
                panel_width = float(node.get('panelWidth'))
                panel_height = float(node.get('panelHeight'))
 
                if diameter <= 0 or depth <= 0:
                    pass
                else:
                    """
                    is_horizontal = False
                    if panel_width > 0 and panel_height > 0:
                        is_horizontal = panel_width >= panel_height
                        center_x = x + (diameter / 2.0)
                        center_y = y + (diameter / 2.0)
                    else:
                        center_x = y + (diameter / 2.0)
                        center_y = x + (diameter / 2.0)
                    """

                    point = f"({x},{-y},0)"

                    holes.append({
                        "point": point,
                        "diameter": diameter,
                        "depth": depth,
                        "direction": 1,
                        "positionSide": 1,
                        "drillDirection": "(0,0,-1)"
                    })

            for value in node.values():
                if isinstance(value, (dict, list, tuple, set)):
                    stack.append(value)

        elif isinstance(node, (list, tuple, set)):
            stack.extend(node)

    return {
        "slottings": slottings,
        "holes": holes
    }


def BordersUtil(borders) -> Dict[str, float]:
    """
    Convierte los datos de borders a formato bandings.
    Formato esperado: JSON con claves 0,1,2,3 donde:
    0 = top, 1 = bottom, 2 = right, 3 = left
    """
    THICKNESS_MAP = {
        '1': 1,
        '2': 2,
        '3': 3,
        '4': 4,
        'A': 5,
        'B': 6,
        'C': 7,
        'D': 8,
        'E': 9,
        'F': 10,
        'G': 11,
        'H': 12,
        'I': 13,
        'J': 14,
        'K': 15,
        'L': 16,
        'M': 17,
        'N': 18,
        'O': 19,
        'P': 20,
        'Q': 21,
        'R': 22,
        'S': 23,
        'T': 24,
        'U': 25,
        'V': 26,
        'W': 27,
        'X': 28,
        'Y': 29,
        'Z': 30
    }

    if not borders:
        return {"top": 0, "right": 0, "bottom": 0, "left": 0}

    # Si borders es un dict (JSON parseado), procesarlo directamente
    if isinstance(borders, dict):
        return {
            "top": THICKNESS_MAP.get(borders.get('0', {}).get('thickness', '0'), 0),
            "bottom": THICKNESS_MAP.get(borders.get('1', {}).get('thickness', '0'), 0),
            "left": THICKNESS_MAP.get(borders.get('2', {}).get('thickness', '0'), 0),
            "right": THICKNESS_MAP.get(borders.get('3', {}).get('thickness', '0'), 0)
        }

    # Si borders es string, intentar parsearlo como JSON
    if isinstance(borders, str):
        borders = borders.strip()

        # Intentar parsear como JSON
        try:
            borders_data = json.loads(borders)
            return {
                "top": THICKNESS_MAP.get(borders_data.get('0', {}).get('thickness', '0'), 0),
                "bottom": THICKNESS_MAP.get(borders_data.get('1', {}).get('thickness', '0'), 0),
                "left": THICKNESS_MAP.get(borders_data.get('2', {}).get('thickness', '0'), 0),
                "right": THICKNESS_MAP.get(borders_data.get('3', {}).get('thickness', '0'), 0)
            }
        except (json.JSONDecodeError, ValueError):
            pass

    return {"top": 0, "bottom": 0, "right": 0,  "left": 0}


def OrderUtil(panels, project: Dict[str, Any], customer_id: int = 1) -> Dict[str, Any]:
    """
    Convierte los datos de paneles al formato JSON del optimizador.
    """
    boards = []

    for panel in panels:
        print("Processing panel:", panel)
        if not panel.get('depth') or not panel.get('width'):
            continue

        # Material - Procesar JSON string si es necesario
        tablero = panel.get('tablero')
        if isinstance(tablero, str):
            try:
                tablero = json.loads(tablero)
            except (json.JSONDecodeError, ValueError):
                tablero = None

        if not tablero:
            continue

        material = {
            "id": tablero.get('id'),
            "name": tablero.get('name'),
            "height": tablero.get('height')
        }

        print("Material processed:", material)
        #{
        #    "name": "",
        #    "color": "blanco",
        #    "height": 18
        #}

        # Profundidad de corte y ancho/profundidad de tablero
        height = material.get('height')

        # Procesar cuts si existe
        points = []
        if panel.get('cuts'):
            points = PointsUtil(height, panel.get('cuts'))

        # Procesar borders
        bandings = BordersUtil(panel.get('borders'))

        # RRotacion
        texture = ""
        if panel.get('texture'):
            texture = "有纹理"

        # Calcular dimensiones con bandings
        depth = panel.get('depth', 0)
        width = panel.get('width', 0)

        # Agregar la clave del panel a la descripción
        description_with_key = f"{panel.get('description', '').strip()} #{panel.get('key', '')}".strip()

        board = {
            "material": material,
            "quantity": panel.get('quantity', 1),
            "dimensions": {
                "depth": depth,
                "width": width
            },
            "mapsType": texture,
            "bandings": bandings,
            "name": description_with_key,
            "points": points,
            "figure": panel.get('cuts') if panel.get('cuts') else None,
            "holes": None,
            "slottings": None,
            "special": {
                "borders": panel.get('borders', None),
                "edges": panel.get('edges', None)
            }
        }

        machinings = get_machinings(panel.get('params'))

        if machinings["slottings"]:
            board["slottings"] = machinings["slottings"]

        print("\n\nMachinings slottings:", machinings["slottings"])
        print("\n\n")

        if machinings["holes"]:
            board["holes"] = machinings["holes"]

        boards.append(board)

    data = {
        "project": project,
        "customer": customer_id,
        "boards": boards
    }

    return data

def cache_get(key: str) -> Any:
    """
    Obtiene datos del caché de Redis.

    Args:
        key: Clave única para identificar el dato en caché
    Returns:
        El dato almacenado en caché o None si no existe
    """
    return cache.get(key)

def cache_set(key: str, data: Any, timeout: int = 180) -> None:
    """
    Almacena datos en caché de Redis.

    Args:
        key: Clave única para identificar el dato en caché
        data: Diccionario, objeto de modelo u otro dato serializable a almacenar
        timeout: Tiempo de expiración del caché en segundos (por defecto 5 minutos)
    """
    cache.set(key, data, timeout=timeout)


def cache_delete(key: str) -> None:
    """
    Elimina un objeto del caché de Redis.

    Args:
        key: Clave única del dato a eliminar
    """
    cache.delete(key)

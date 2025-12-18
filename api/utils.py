def edgebanding(data) -> dict:
    result = {}

    for panel in data:
        # material puede ser FK, usar material_id si existe
        material = getattr(panel, "material_id", None)
        if material is None:
            material = getattr(panel, "material", "")
        material_id = str(material) if material is not None else ""
        if not material_id:
            continue

        quantity = getattr(panel, "quantity", 1) or 1

        edges = getattr(panel, "edges", None)
        borders = getattr(panel, "borders", None)

        # usar edges si existe y es dict; sino borders
        source_data = edges if isinstance(edges, dict) and edges else (
            borders if isinstance(borders, dict) and borders else None
        )
        if source_data is None:
            continue

        material_totals = {}

        for key, item in source_data.items():
            # item ya es dict (segun tu DB)
            value = item.get("value", "")
            length = item.get("length", 0) or 0
            type_key = item.get("type", "manual") or "manual"

            if value not in material_totals:
                material_totals[value] = {"manual": 0, "auto": 0}

            material_totals[value][type_key] += length * quantity

        # fusion con resultado general
        if material_totals:
            if material_id not in result:
                result[material_id] = material_totals
            else:
                for value, type_data in material_totals.items():
                    if value not in result[material_id]:
                        result[material_id][value] = type_data
                    else:
                        result[material_id][value]["manual"] += type_data["manual"]
                        result[material_id][value]["auto"] += type_data["auto"]

    return result

def get_edgebanding_thickness(descripcion: str) -> str:
    """
    Determina el grosor del tapacanto basado en la descripción

    Args:
        descripcion (str): Descripción del producto tapacanto

    Returns:
        str: Grosor ('1', '2', '3', o '0.4')
    """
    descripcion = descripcion.upper()

    espesores = {
        '1': ['1MM', '1X22', '22X1MM', '40X1'],
        '2': ['2X22', '22X2'],
        '3': ['3X22', '22X3', '3X22MM', '22X3MM', '40X3MM'],
        '0.4': ['0.40X22', '0.45X22', '0.45', '40X01', '40X0.45', '40*0.45', '40X1.7']
    }

    for grosor, patrones in espesores.items():
        for patron in patrones:
            if patron in descripcion:
                return grosor

    return '1'  # Default

def json_to_lines(data: dict) -> list:
    """
    Convierte datos JSON de tableros al formato requerido por el optimizador.
    Maneja correctamente todos los valores null/None incluyendo points.

    Args:
        data (dict): Datos JSON con la estructura de boards

    Returns:
        list: Lista 'lines' con el formato requerido por el optimizador
    """
    lines = []

    for board in data.get("boards", []):
        # Obtener datos básicos del tablero
        material = (
            board.get("material", {}).get("id", ""),
            board.get("material", {}).get("name", ""),
            board.get("material", {}).get("height", 18)
        )

        quantity = board.get("quantity", 1)
        dimensions = (
            board.get("dimensions", {}).get("depth", 0),
            board.get("dimensions", {}).get("width", 0)
        )
        maps_type = board.get("mapsType", "")

        # Obtener datos de bordes (bandings)
        bandings = board.get("bandings", {})
        bandings_tuple = (
            bandings.get("top", 0),
            bandings.get("bottom", 0),
            bandings.get("left", 0),
            bandings.get("right", 0),
        )

        name = board.get("name", "")

        # Procesar perforaciones - manejar null
        holes_data = board.get("holes")
        holes = holes_data if holes_data else None

        # Procesar ranuras - manejar null
        slottings_data = board.get("slottings")
        slottings = slottings_data if slottings_data else None

        # Procesar puntos (contorno) - solo cuando no existan holes o slottings
        points = None
        if not holes and not slottings:
            points_data = board.get("points")
            if points_data is not None and isinstance(points_data, list) and len(points_data) > 0:
                try:
                    points = tuple(
                        [
                            (p["start"][0], p["start"][1]),
                            (p["end"][0], p["end"][1]),
                            p["arcDirection"],
                            p["radius"],
                            p["cutHeight"] 
                        ]
                        for p in points_data
                    )
                except (KeyError, IndexError, TypeError) as e:
                    points = None


        # Construir la línea completa para este tablero
        board_line = [
            material,
            quantity,
            dimensions,
            maps_type,
            bandings_tuple,
            name,
            points,
            holes,
            slottings
        ]

        lines.append(board_line)

    return lines



def group_small_boards_data(
    data: dict,
    saw_width: int = 4,
    small_dim_threshold: int = 100,
    perimeter_threshold: int = 600,
    max_grouping_length: int = 450
) -> dict:
    """
    Agrupa piezas pequeñas en el JSON antes de convertir a líneas.
    Criterios: depth ≤ small_dim_threshold o width ≤ small_dim_threshold o perímetro < perimeter_threshold
    
    Args:
        data (dict): Datos JSON con estructura de boards
        small_dim_threshold (int): Umbral para dimensión pequeña (default: 100)
        perimeter_threshold (int): Umbral de perímetro para agrupar (default: 600)
        saw_width (int): Ancho de corte de la sierra (default: 4)
        max_grouping_length (int): Longitud máxima para agrupar piezas (default:

        
    Returns:
        dict: Data modificada con boards agrupados
    """
    boards = data.get("boards", [])
    grouped_boards = []
    
    no_group_keywords = [
        "CORTEESPECIALD", "CORTEESPECIALG", "C45JALADORD", "C45JALADOR",
        "HUECO BISAGRA", "HUECOBISAGRA", "CORTE ESPECIAL", "CORTEESPECIAL",
        "ENGROSADO", "CORTE 45", "C45UNION", "CORTE45", "CANTOD", "CANTOG",
        "RANURA", "CANAL"
    ]
    
    for board in boards:
        depth = board.get("dimensions", {}).get("depth", 0)
        width = board.get("dimensions", {}).get("width", 0)
        perimeter = 2 * (depth + width)

        # Si no es pieza pequeña, añadir sin cambios
        if depth > small_dim_threshold and width > small_dim_threshold and perimeter >= perimeter_threshold:
            grouped_boards.append(board)
            continue

        # REGLAS PARA EVITAR AGRUPAR

        # Validar si nombre contiene palabras especiales
        name = board.get("name", "").upper()
        if any(keyword in name for keyword in no_group_keywords):
            grouped_boards.append(board)
            continue

        # Validar que points, holes y slottings estén vacíos
        points = board.get("points")
        holes = board.get("holes")
        slottings = board.get("slottings")
        
        has_points = points and (not isinstance(points, list) or len(points) > 0)
        has_holes = holes and (not isinstance(holes, list) or len(holes) > 0)
        has_slottings = slottings and (not isinstance(slottings, list) or len(slottings) > 0)
        
        if has_points or has_holes or has_slottings:
            grouped_boards.append(board)
            continue

        # Validar special (edges/borders) - si tiene thickness diferente de "4" o "0" no agrupar
        special = board.get("special")
        if special:
            # edges tiene prioridad sobre borders
            edge_data = special.get("edges") if special.get("edges") else special.get("borders")
            if edge_data and isinstance(edge_data, dict):
                has_invalid_thickness = False
                for key, edge_item in edge_data.items():
                    if isinstance(edge_item, dict):
                        thickness = str(edge_item.get("thickness", "0"))
                        if thickness not in ("0", "4"):
                            has_invalid_thickness = True
                            break
                if has_invalid_thickness:
                    grouped_boards.append(board)
                    continue

        # Obtener cantidad
        quantity = board.get("quantity", 1)
        
        # Si quantity es 1, no hay nada que agrupar
        if quantity <= 1:
            grouped_boards.append(board)
            continue
        
        # FIN REGLAS 


        # Es pieza pequeña con quantity > 1, proceder con agrupamiento
        small_dim = min(depth, width)
        large_dim = max(depth, width)
        is_width_small = width <= depth
        
        # Calcular cuántas piezas caben en 450mm
        pieces_per_group = (max_grouping_length - saw_width) // (small_dim + saw_width)
        pieces_per_group = max(1, pieces_per_group)
        
        # Agrupar la cantidad total
        remaining = quantity
        while remaining > 0:
            current_group_qty = min(pieces_per_group, remaining)
            
            # Calcular nueva dimensión agrupada
            grouped_width = current_group_qty * small_dim + (current_group_qty - 1) * saw_width
            
            # Reconstruir dimensiones según cuál era pequeña
            if is_width_small:
                new_depth = large_dim
                new_width = grouped_width
            else:
                new_depth = grouped_width
                new_width = large_dim
            
            # Crear nombre con info de agrupamiento
            bandings_tuple = board.get("bandings", {})
            bandings_str = f"({int(bandings_tuple.get('top', 0))}{int(bandings_tuple.get('bottom', 0))}{int(bandings_tuple.get('left', 0))}{int(bandings_tuple.get('right', 0))})"
            group_info = f"[{current_group_qty}x{depth}x{width}{bandings_str}]"
            original_name = board.get("name", "")
            new_name = f"{group_info} {original_name}" if original_name else group_info
            
            # Crear nuevo board agrupado
            grouped_board = board.copy()
            grouped_board["quantity"] = 1
            grouped_board["dimensions"] = {
                "depth": new_depth,
                "width": new_width
            }
            grouped_board["name"] = new_name
            
            grouped_boards.append(grouped_board)
            remaining -= current_group_qty
    
    data["boards"] = grouped_boards
    return data

# Ejemplos de JSON que maneja correctamente:
"""
Ejemplo 1 - Points como null:
{
  "boards": [
    {
      "quantity": 1,
      "dimensions": {"width": 500, "height": 480},
      "mapsType": "有纹理",
      "bandings": {"top": 1, "right": 1, "bottom": 1, "left": 1},
      "name": "L side plate",
      "points": null,
      "holes": null,
      "slottings": null
    }
  ]
}

Ejemplo 2 - Points como array vacío:
{
  "boards": [
    {
      "quantity": 1,
      "dimensions": {"width": 500, "height": 480},
      "mapsType": "有纹理",
      "bandings": {"top": 1, "right": 1, "bottom": 1, "left": 1},
      "name": "R side plate",
      "points": [],
      "holes": null,
      "slottings": null
    }
  ]
}

Ejemplo 3 - Points faltante:
{
  "boards": [
    {
      "quantity": 1,
      "dimensions": {"width": 500, "height": 480},
      "mapsType": "有纹理",
      "bandings": {"top": 1, "right": 1, "bottom": 1, "left": 1},
      "name": "Bottom plate",
      "holes": null,
      "slottings": null
    }
  ]
}
"""
"""
def test_null_handling():
    test_data = {
        "boards": [
            {
                "quantity": 1,
                "dimensions": {"width": 500, "height": 480},
                "mapsType": "有纹理",
                "bandings": {"top": 1, "right": 1, "bottom": 1, "left": 1},
                "name": "Test Board with nulls",
                "points": None,  # Explícitamente null
                "holes": None,
                "slottings": None
            },
            {
                "quantity": 1,
                "dimensions": {"width": 480, "height": 464},
                "mapsType": "有纹理",
                "bandings": {"top": 1, "right": 1, "bottom": 1, "left": 1},
                "name": "Test Board with empty arrays",
                "points": [],  # Array vacío
                "holes": [],
                "slottings": []
            }
        ]
    }
    
    lines = json_to_lines(test_data)
    
    # Verificar que ambos tableros tienen None en points, holes y slottings
    for line in lines:
        print(f"Board: {line[4]}")
        print(f"Points: {line[5]}")
        print(f"Holes: {line[6]}")
        print(f"Slottings: {line[7]}")
        print("---")
    
    return lines

# Para probar: test_null_handling()
"""
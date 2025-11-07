
def edgebanding(data: dict) -> dict:
    result = {}

    for board in data.get("boards", []):
        material_id = str(board.get("material", {}).get("id", ""))
        quantity = board.get("quantity", 1)
        if not material_id:
            continue

        special = board.get("special", {})
        if not special:
            continue

        edges = special.get("edges")
        borders = special.get("borders")

        #EN ESTA DATA PRIORIZA LOS EDGES(seria cantos especiales) SOBRE LOS BORDERS (seria la usada de 4 caracteres)
        source_data = None
        if edges is not None and isinstance(edges, dict) and edges:
            source_data = edges
        elif borders is not None and isinstance(borders, dict) and borders:
            source_data = borders

        if source_data is None:
            continue

        material_totals = {}
        for key, item in source_data.items():
            value = item.get("value", "")
            length = item.get("length", 0)
            type_key = item.get("type", "manual")

            if value not in material_totals:
                material_totals[value] = {"manual": 0, "auto": 0}

            material_totals[value][type_key] += (length * quantity)

        if material_totals:
            if material_id in result:
                for value, type_data in material_totals.items():
                    if value in result[material_id]:
                        result[material_id][value]["manual"] += type_data["manual"]
                        result[material_id][value]["auto"] += type_data["auto"]
                    else:
                        result[material_id][value] = type_data
            else:
                result[material_id] = material_totals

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
        uuid = str(board.get("uuid", ""))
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

        # Procesar puntos (contorno) - manejar null explícitamente
        points_data = board.get("points")
        points = None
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
                # Si hay error en la estructura de points, mantener como None
                points = None

        # Procesar perforaciones - manejar null
        holes_data = board.get("holes")
        holes = None
        if holes_data is not None and isinstance(holes_data, list) and len(holes_data) > 0:
            try:
                holes = tuple(
                    [
                        (h["position"][0], h["position"][1]),
                        h["diameter"],
                        h["depth"]
                    ]
                    for h in holes_data
                )
            except (KeyError, IndexError, TypeError) as e:
                holes = None

        # Procesar ranuras - manejar null
        slottings_data = board.get("slottings")
        slottings = None
        if slottings_data is not None and isinstance(slottings_data, list) and len(slottings_data) > 0:
            try:
                slottings = [
                    [
                        s["positionSide"],
                        (s["start"][0], s["start"][1]),
                        (s["end"][0], s["end"][1]),
                        (s["width"], s["depth"]),
                        s["flag"]
                    ]
                    for s in slottings_data
                ]
            except (KeyError, IndexError, TypeError) as e:
                slottings = None


        # Construir la línea completa para este tablero
        board_line = [
            uuid,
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
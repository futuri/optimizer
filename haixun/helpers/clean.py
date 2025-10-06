def _as_str(val):
    return str(val)

def _filter_attrs(d):
    resultado = {}
    for clave, valor in d.items():
        if not (isinstance(valor, str)):
            resultado[clave] = _as_str(valor)
        else:
            resultado[clave] = valor.strip()
    return resultado

def parse_plate_line(line: str, start_idx=0, default_height=18):
    # linea: "cantidad, width, depth, bandBack, bandRight, bandFront, bandLeft, mapsType"
    qty, w, d, bb, br, bf, bl, mt = line.split(',')
    plates = []
    for i in range(int(qty)):
        idx = start_idx + len(plates)
        plates.append(
            Plate(
                plateNumber=idx,
                CabinetName="Cabinet-X",        # ajusta según tu contexto
                plateNickName="",
                width=float(w), depth=float(d),
                height=default_height,
                plateFlag=0,
                mapsType=mt,
                bandings=[Banding(float(bb), float(br), float(bf), float(bl))],
                slottings=[]
            )
        )
    return plates
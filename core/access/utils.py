def format_access_date(dt):
    """Formatear fecha para Access"""
    if dt is None:
        return None
    return f"#{dt.strftime('%Y-%m-%d')}#"


def format_access_datetime(dt):
    """Formatear datetime para Access"""
    if dt is None:
        return None
    return f"#{dt.strftime('%Y-%m-%d %H:%M:%S')}#"


def format_access_time(t):
    """Formatear time para Access"""
    if t is None:
        return None
    return f"#{t.strftime('%H:%M:%S')}#"


def convert_access_boolean(value):
    """Convertir booleano de Access"""
    if value == -1:
        return True
    elif value == 0:
        return False
    return value
import json
from django import template
from functools import lru_cache
from django.conf import settings
from django.utils.safestring import mark_safe
import os
import hashlib

register = template.Library()

@register.filter
def jsonify(value):
    return json.dumps(value)


@register.filter
def safe_html(value):
    return mark_safe(value)

@register.filter
def multiply(value, arg):
    """Multiplica dos valores"""
    try:
        return int(value) * int(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def add(value, arg):
    """Suma dos valores"""
    try:
        return int(value) + int(arg)
    except (ValueError, TypeError):
        return 0

@lru_cache(maxsize=256)
@register.simple_tag
def version(path):
    if not path:
        return ''
    full = os.path.join(settings.BASE_DIR, 'static', path.lstrip('/'))
    try:
        with open(full, 'rb') as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        return f"{settings.STATIC_URL.rstrip('/')}/{path.lstrip('/')}?v={digest}"
    except FileNotFoundError:
        return f"{settings.STATIC_URL.rstrip('/')}/{path.lstrip('/')}"

@register.filter
def material(value):
    """Formatea descripciones de materiales con abreviaciones"""
    if not value:
        return value
    replacements = {
        "MDF MEDELACK FOLIO": "M. M. FOLIO",
        "T. MELAMINA": "T. M.",
        "TAPACANTO": "T.",
    }
    result = str(value)
    for old, new in replacements.items():
        result = result.replace(old, new)
    return result

@register.filter
def color_canto(canto):
    """Devuelve color basado en el valor canto: 0=plomo, 1-3=rojo, 4=azul"""
    try:
        canto_val = int(canto) if canto else 0
    except (ValueError, TypeError):
        canto_val = 0
    
    if canto_val == 0:
        return "#010101"
    elif canto_val in (1, 2, 3):
        return "#dc2626"
    elif canto_val == 4:
        return "#2563eb"
    return "#010101"

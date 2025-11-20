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
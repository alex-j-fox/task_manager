import os
from django import template

register = template.Library()


@register.filter
def filename(value):
    """Возвращает только имя файла без пути"""
    if value:
        return os.path.basename(value)
    return ''


@register.filter
def filesize(value):
    """Форматирует размер файла"""
    if value:
        size = value.size if hasattr(value, 'size') else value
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    return ''


@register.filter
def file_extension(value):
    """Возвращает расширение файла"""
    if value:
        return os.path.splitext(value)[1].lower()
    return ''

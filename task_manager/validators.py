from django.core.exceptions import ValidationError


def validate_file_size(value, max_size=5 * 1024 * 1024):
    """Проверка размера файла"""
    if value.size > max_size:
        raise ValidationError(f'File size exceeds {max_size // 1024 // 1024} MB')


def validate_video_extension(value):
    """Проверка расширения видео"""
    import os
    ext = os.path.splitext(value.name)[1].lower()
    allowed = ['.mp4', '.mov', '.avi', '.webm']
    if ext not in allowed:
        raise ValidationError(f'Unsupported video format. Allowed: {", ".join(allowed)}')

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def sort_header(field_name, current_sort, label, request=None):
    """Генерирует заголовок для сортировки"""

    # Определяем состояние
    is_asc = current_sort == field_name
    is_desc = current_sort == f'-{field_name}'

    # Определяем иконку
    if is_asc:
        icon = '▲'
        active_class = 'active'
    elif is_desc:
        icon = '▼'
        active_class = 'active'
    else:
        icon = '▼'
        active_class = ''

    # Определяем следующую сортировку
    next_sort = field_name if is_desc else f'-{field_name}'

    # Сохраняем параметры
    if request:
        params = request.GET.copy()
        params['sort'] = next_sort
        url = f'?{params.urlencode()}'
    else:
        url = f'?sort={next_sort}'

    html = f'''
    <a href="{url}" class="d-flex align-items-end text-black">
        {label}
        <span class="sort-arrow {active_class} mx-1">{icon}</span>
    </a>
    '''

    return mark_safe(html)

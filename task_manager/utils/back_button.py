from django.urls import reverse
from urllib.parse import urlencode


class BackButton:
    """Универсальный класс для работы с кнопкой Назад"""

    def __init__(self, request):
        self.request = request

    def get_url(self, default_url='tasks_index', preserve_params=None, exclude_current=True):
        """Получить URL для кнопки назад"""

        # Приоритет 1: параметр next в GET
        next_url = self.request.GET.get('next')
        if next_url:
            return next_url

        # Приоритет 2: сохраненный URL перед редактированием (НОВЫЙ!)
        saved_back_url = self.request.session.get('saved_back_url')
        if saved_back_url:
            # Проверяем, не является ли сохраненный URL текущей страницей
            current_url = self.request.build_absolute_uri()
            if exclude_current and saved_back_url != current_url:
                return saved_back_url

        # Приоритет 3: сохраненные параметры в сессии
        if preserve_params is None:
            preserve_params = ['status', 'executor', 'labels', 'self_tasks', 'page']

        params = {}
        for param in preserve_params:
            value = self.request.session.get(f'back_{param}')
            if value:
                params[param] = value

        if params:
            base_url = reverse(default_url)
            return f"{base_url}?{urlencode(params)}"

        # Приоритет 4: HTTP_REFERER (только если не равен текущей странице)
        referer = self.request.META.get('HTTP_REFERER')
        if referer:
            current_url = self.request.build_absolute_uri()
            if referer != current_url:
                return referer

        # Приоритет 5: дефолтный URL
        return reverse(default_url)

    def save_back_url(self, url):
        """Сохранить URL для возврата"""
        if url:
            self.request.session['saved_back_url'] = url
            return True
        return False

    def clear_back_url(self):
        """Очистить сохраненный URL"""
        if 'saved_back_url' in self.request.session:
            del self.request.session['saved_back_url']
            return True
        return False

    def save_params(self, params):
        """Сохранить параметры в сессию"""
        for key, value in params.items():
            if value:
                self.request.session[f'back_{key}'] = value
            elif f'back_{key}' in self.request.session:
                del self.request.session[f'back_{key}']

    def clear_params(self, params=None):
        """Очистить сохраненные параметры"""
        if params is None:
            params = ['status', 'executor', 'labels', 'self_tasks', 'page']
        for param in params:
            session_key = f'back_{param}'
            if session_key in self.request.session:
                del self.request.session[session_key]

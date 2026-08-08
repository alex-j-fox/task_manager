from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django_filters.views import FilterView

from task_manager.mixins import (CustomIndexView,
                                 CustomCreateView,
                                 CustomUpdateView,
                                 CustomDetailView,
                                 CustomDeleteView)
from task_manager.tasks.forms import TaskForm, TaskFilterForm
from task_manager.tasks.models import Task
from task_manager.utils import BackButton

import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from task_manager.statuses.models import Status


class IndexView(FilterView, CustomIndexView):
    template_name = 'tasks/index.html'
    model = Task
    filterset_class = TaskFilterForm
    context_object_name = 'tasks'

    def get(self, request, *args, **kwargs):
        # Сохраняем URL списка для возврата
        back_btn = BackButton(request)
        back_btn.save_back_url(request.get_full_path())
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        # Сохраняем параметры фильтрации
        back_btn = BackButton(self.request)
        back_btn.save_params({
            'status': self.request.GET.get('status', ''),
            'executor': self.request.GET.get('executor', ''),
            'labels': self.request.GET.get('labels', ''),
            'self_tasks': self.request.GET.get('self_tasks', ''),
            'page': self.request.GET.get('page', ''),
        })

        sort_by = self.request.GET.get('sort', '-id')

        valid_sort_fields = ['id', '-id', 'name', '-name', 'code', '-code',  'status', '-status', 'author', '-author', 'executor', '-executor', 'created_at', '-created_at']
        if sort_by not in valid_sort_fields:
            sort_by = '-id'

        return queryset.order_by(sort_by)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_sort'] = self.request.GET.get('sort', '-id')
        context['status'] = self.request.GET.get('status', '')
        context['executor'] = self.request.GET.get('executor', '')
        context['labels'] = self.request.GET.get('labels', '')
        context['self_tasks'] = self.request.GET.get('self_tasks', '')
        context['page'] = self.request.GET.get('page', '1')
        # Добавляем список всех статусов
        context['available_statuses'] = Status.objects.all()

        return context

    @login_required
    @require_POST
    def update_task_status(request, task_id):
        """API для обновления статуса задачи"""
        try:
            data = json.loads(request.body)
            status_id = data.get('status_id')

            if not status_id:
                return JsonResponse({'error': 'Status ID required'}, status=400)

            task = get_object_or_404(Task, id=task_id)
            status = get_object_or_404(Status, id=status_id)

            # Проверка прав (опционально)
            if task.author != request.user and task.executor != request.user:
                return JsonResponse({'error': 'Permission denied'}, status=403)

            task.status = status
            task.save()

            return JsonResponse({
                'success': True,
                'task_id': task.id,
                'status_id': status.id,
                'status_name': status.name,
                'status_color': status.color if hasattr(status, 'color') else 'secondary'
            })

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class TaskCreateView(CustomCreateView):
    template_name = 'tasks/create.html'
    model = Task
    form_class = TaskForm
    success_url = reverse_lazy('tasks_index')
    success_message = _('Task successfully created')

    def dispatch(self, request, *args, **kwargs):
        # При входе на страницу создания сохраняем referer
        back_btn = BackButton(request)
        referer = request.META.get('HTTP_REFERER')
        current_url = request.build_absolute_uri()

        if referer and referer != current_url:
            if 'login' not in referer and 'error' not in referer:
                back_btn.save_back_url(referer)

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('tasks_index')
        context['next_url'] = self.request.GET.get('next', '')

        return context

    def get_success_url(self):
        """После успешного создания возвращаемся на страницу с фильтрами"""
        back_btn = BackButton(self.request)
        back_btn.clear_back_url()
        return back_btn.get_url('tasks_index')

    def form_valid(self, form):
        """
        Обработка формы после ее валидации.

        Устанавливает текущего пользователя в качестве автора задачи.
        """
        form.instance.author = self.request.user
        response = super().form_valid(form)
        return response


class TaskDetailView(CustomDetailView):
    template_name = 'tasks/detail.html'
    model = Task
    pk_url_kwarg = 'pk'
    context_object_name = 'task'
    form_class = TaskForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('tasks_index')
        context['next_url'] = self.request.GET.get('next', '')
        context['available_statuses'] = Status.objects.all()

        return context


class TaskUpdateView(CustomUpdateView):
    template_name = 'tasks/update.html'
    form_class = TaskForm
    model = Task
    success_url = reverse_lazy('tasks_index')
    success_message = _('Task successfully updated')

    def dispatch(self, request, *args, **kwargs):
        # При входе на страницу редактирования сохраняем referer
        back_btn = BackButton(request)
        referer = request.META.get('HTTP_REFERER')
        current_url = request.build_absolute_uri()

        if referer and referer != current_url:
            # Проверяем, что это не страница логина и не страница ошибки
            if 'login' not in referer and 'error' not in referer:
                back_btn.save_back_url(referer)

        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Добавляем файлы в аргументы формы
        if self.request.method in ('POST', 'PUT'):
            kwargs.update({
                'data': self.request.POST,
                'files': self.request.FILES,
            })
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('tasks_index')
        context['next_url'] = self.request.GET.get('next', '')

        return context

    def get_success_url(self):
        """После успешного редактирования возвращаемся на страницу с фильтрами"""
        back_btn = BackButton(self.request)
        back_btn.clear_back_url()
        return back_btn.get_url('tasks_index')


class TaskDeleteView(CustomDeleteView):
    template_name = 'tasks/delete.html'
    model = Task
    success_url = reverse_lazy('tasks_index')
    success_message = _('Task successfully deleted')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('tasks_index')
        context['next_url'] = self.request.GET.get('next', '')

        return context

    def get_success_url(self):
        """После успешного удаления возвращаемся на страницу с фильтрами"""
        back_btn = BackButton(self.request)
        back_btn.clear_back_url()
        return back_btn.get_url('tasks_index')

    def dispatch(self, request, *args, **kwargs):
        """
        Проверка прав на удаление задачи.

        Неавторизованный пользователь перенаправляется на страницу входа.
        Авторизованный пользователь не может удалять задачу, если не является
        её автором
        """
        response = super().dispatch(request, *args, **kwargs)
        if response.status_code != 302:
            task = self.get_object()
            if task.author != request.user:
                messages.error(request,
                               _('Only the author can delete the task'))
                return redirect(self.success_url)
        return response

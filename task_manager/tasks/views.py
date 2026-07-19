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


class IndexView(FilterView, CustomIndexView):
    template_name = 'tasks/index.html'
    model = Task
    filterset_class = TaskFilterForm
    context_object_name = 'tasks'

    def get_queryset(self):
        queryset = super().get_queryset()
        sort_by = self.request.GET.get('sort', '-id')

        valid_sort_fields = ['id', '-id', 'name', '-name', 'status', '-status', 'author', '-author', 'executor', '-executor', 'created_at', '-created_at']
        if sort_by not in valid_sort_fields:
            sort_by = '-id'

        return queryset.order_by(sort_by)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_sort'] = self.request.GET.get('sort', '-id')
        return context


class TaskCreateView(CustomCreateView):
    template_name = 'tasks/create.html'
    model = Task
    form_class = TaskForm
    success_url = reverse_lazy('tasks_index')
    success_message = _('Task successfully created')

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


class TaskUpdateView(CustomUpdateView):
    template_name = 'tasks/update.html'
    form_class = TaskForm
    model = Task
    success_url = reverse_lazy('tasks_index')
    success_message = _('Task successfully updated')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Добавляем файлы в аргументы формы
        if self.request.method in ('POST', 'PUT'):
            kwargs.update({
                'data': self.request.POST,
                'files': self.request.FILES,
            })
        return kwargs


class TaskDeleteView(CustomDeleteView):
    template_name = 'tasks/delete.html'
    model = Task
    success_url = reverse_lazy('tasks_index')
    success_message = _('Task successfully deleted')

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

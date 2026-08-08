from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

from task_manager.mixins import (CustomIndexView,
                                 CustomCreateView,
                                 CustomUpdateView,
                                 CustomDeleteView)
from task_manager.statuses.forms import StatusForm
from task_manager.statuses.models import Status
from task_manager.utils import BackButton


class IndexView(CustomIndexView):
    template_name = 'statuses/index.html'
    model = Status
    context_object_name = 'statuses'


class StatusCreateView(CustomCreateView):
    template_name = 'statuses/create.html'
    form_class = StatusForm
    model = Status
    success_url = reverse_lazy('statuses_index')
    success_message = _('Status successfully created')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('statuses_index')
        context['next_url'] = self.request.GET.get('next', '')

        return context


class StatusUpdateView(CustomUpdateView):
    template_name = 'statuses/update.html'
    form_class = StatusForm
    model = Status
    success_url = reverse_lazy('statuses_index')
    success_message = _('Status successfully updated')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('statuses_index')
        context['next_url'] = self.request.GET.get('next', '')

        return context


class StatusDeleteView(CustomDeleteView):
    template_name = 'statuses/delete.html'
    model = Status
    success_url = reverse_lazy('statuses_index')
    success_message = _('Status successfully deleted')
    protected_error_message = _('Cannot delete status because it is in use')
    redirect_url = reverse_lazy('statuses_index')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем URL для кнопки "Назад"
        back_btn = BackButton(self.request)
        context['back_url'] = back_btn.get_url('statuses_index')
        context['next_url'] = self.request.GET.get('next', '')

        return context

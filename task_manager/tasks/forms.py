import django_filters
from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from task_manager.labels.models import Label
from task_manager.tasks.models import Task

User = get_user_model()


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            'name',
            'description',
            'status',
            'executor',
            'labels',
            'image',
            'video',
            'attachment',
            'image_alt'
        )
        required_fields = ('name', 'description', 'status')
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'video': forms.FileInput(attrs={'class': 'form-control', 'accept': 'video/*'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),
            'image_alt': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # Проверка размера
            if image.size > 5 * 1024 * 1024:  # 5 MB
                raise forms.ValidationError('Image file too large (> 5 MB)')

            # Проверка типа
            if not image.content_type.startswith('image/'):
                raise forms.ValidationError('File is not an image')
        return image

    def clean_video(self):
        video = self.cleaned_data.get('video')
        if video:
            # Проверка размера
            if video.size > 100 * 1024 * 1024:  # 100 MB
                raise forms.ValidationError('Video file too large (> 100 MB)')

            # Проверка расширения
            allowed = ['mp4', 'mov', 'avi', 'webm']
            ext = video.name.split('.')[-1].lower()
            if ext not in allowed:
                raise forms.ValidationError(f'Unsupported video format. Allowed: {", ".join(allowed)}')
        return video


class TaskFilterForm(django_filters.FilterSet):
    labels = django_filters.ModelChoiceFilter(label=_('Label'),
                                              queryset=Label.objects.all())
    self_tasks = django_filters.BooleanFilter(label=_('Only your tasks'),
                                              widget=forms.CheckboxInput,
                                              method='filter_by_self_tasks',
                                              required=False)

    def filter_by_self_tasks(self, queryset, author, value):
        """
        Фильтрация задач по текущему пользователю.
        """
        if value:
            return queryset.filter(author=self.request.user)
        return queryset

    class Meta:
        model = Task
        fields = ['status', 'executor']

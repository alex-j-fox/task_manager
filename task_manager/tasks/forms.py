import os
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
            'code',
            'description',
            'status',
            'executor',
            'labels',
            'image',
            'video',
            'attachment',
        )
        required_fields = ('name', 'description', 'status')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 10, 'cols': 40}),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'video': forms.FileInput(attrs={'class': 'form-control', 'accept': 'video/*'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Изменяем параметры поля после создания
        self.fields['description'].strip = False
        self.fields['description'].required = True
            # Можно поменять виджет
#             self.fields['description'].widget = forms.Textarea(attrs={
#                 'rows': 10,
#                 'cols': 5,
#                 'placeholder': 'Введите подробное описание задачи...'
#             })

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # Проверка размера
            if image.size > 5 * 1024 * 1024:  # 5 MB
                raise forms.ValidationError('Image file too large (> 5 MB)')

            # Проверка типа
            ext = os.path.splitext(image.name)[1].lower()
            allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
            if ext not in allowed_extensions:
                raise forms.ValidationError(_(f'Unsupported image format. Allowed: {", ".join(allowed_extensions)}'))
        return image

    def clean_video(self):
        video = self.cleaned_data.get('video')
        if video:
            # Проверка размера
            if video.size > 100 * 1024 * 1024:  # 100 MB
                raise forms.ValidationError('Video file too large (> 100 MB)')

            # Проверка расширения
            ext = os.path.splitext(video.name)[1].lower()
            allowed_ext = ['.mp4', '.mov', '.avi', '.webm']
            if ext not in allowed_ext:
                raise forms.ValidationError(
                    f'Invalid extension: {ext}. Allowed: {", ".join(allowed_ext)}'
                )
        return video

    def clean_file(self):
        file = self.cleaned_data.get('attachment')
        if file:
            # Проверка размера
            if file.size > 100 * 1024 * 11024:
                raise forms.ValidationError('Attached file too large (> 100 MB)')

            ext = os.path.splitext(file.name)[1].lower()
            allowed_ext = ['.pdf', '.doc', '.docx', '.txt']
            if ext not in allowed_ext:
                raise forms.ValidationError(_(f'Unsupported file format. Allowed: {", ".join(allowed_ext)}'))
        return file

    def clean(self):
        cleaned_data = super().clean()

        # Проверяем, помечены ли файлы для удаления
        for field_name in ['image', 'video', 'attachment']:
            delete_field = f'{field_name}-delete'

            # Если файл помечен для удаления
            if delete_field in self.data and self.data[delete_field] == 'true':
                # Очищаем поле
                cleaned_data[field_name] = None

                # Если есть instance, удаляем файл с диска
                if self.instance and self.instance.pk:
                    current_file = getattr(self.instance, field_name)
                    if current_file:
                        try:
                            if current_file.storage.exists(current_file.name):
                                current_file.storage.delete(current_file.name)
                        except Exception as e:
                            print(f"Error deleting file: {e}")
                        setattr(self.instance, field_name, None)

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Обработка удаления файлов
        for field_name in ['image', 'video', 'attachment']:
            # Проверяем, был ли файл отмечен для удаления
            delete_field = f'{field_name}-delete'

            if delete_field in self.data and self.data[delete_field] == 'true':
                # Убеждаемся, что файл удален из instance
                setattr(instance, field_name, None)

        if commit:
            instance.save()
            self.save_m2m()
        return instance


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

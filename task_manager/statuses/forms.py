from django import forms
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from task_manager.statuses.models import Status


class ColorRadioSelect(forms.RadioSelect):
    """Кастомный виджет для отображения цветов в виде кнопок"""

    def render(self, name, value, attrs=None, renderer=None):
        # Получаем список вариантов
        choices = self.choices
        output = []

        # Генерируем уникальный ID для скрытого поля
        hidden_id = f'id_{name}_hidden'

        # Скрытое поле для хранения значения
        hidden_input = f'<input type="hidden" name="{name}" id="{hidden_id}" value="{value or choices[0][0]}">'
        output.append(hidden_input)

        for index, choice in enumerate(choices):
            color_value, color_name = choice
            is_checked = str(value) == str(color_value) if value else index == 0

            # Создаем HTML для цветной кнопки
            button_html = f'''
            <label class="color-radio-btn { 'checked' if is_checked else '' }">
               <input type="radio" name="{name}_radio" value="{color_value}" {'checked' if is_checked else ''}
                    onchange="document.getElementById('{hidden_id}').value = this.value;
                       document.querySelectorAll('.color-radio-btn').forEach(el => el.classList.remove('checked'));
                       this.closest('.color-radio-btn').classList.add('checked');">
               <span class="color-circle" style="background-color: {color_value};">
                   <span class="check-mark">✓</span>
               </span>
            </label>
            '''
            output.append(button_html)

        return mark_safe('<div class="color-radio-group">' + ''.join(output) + '</div>')


class StatusForm(forms.ModelForm):
    COLOR_CHOICES = [
        ('#007bff', 'Синий'),
        ('#28a745', 'Зеленый'),
        ('#dc3545', 'Красный'),
        ('#ffc107', 'Желтый'),
        ('#17a2b8', 'Голубой'),
        ('#6f42c1', 'Фиолетовый'),
        ('#e83e8c', 'Розовый'),
        ('#fd7e14', 'Оранжевый'),
        ('#20c997', 'Бирюзовый'),
        ('#6c757d', 'Серый'),
    ]

    color = forms.ChoiceField(
        choices=COLOR_CHOICES,
        widget=ColorRadioSelect(),  # Используем кастомный виджет
        initial='#007bff',
        label=_('Color')
    )

    class Meta:
        model = Status
        fields = (
            'name',
            'color'
        )
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название'}),
        }

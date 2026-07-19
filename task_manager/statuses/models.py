from django.db import models
from django.db.models import ProtectedError
from django.utils.translation import gettext_lazy as _


class Status(models.Model):
    name = models.CharField(max_length=50, verbose_name=_('Name'), unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    color = models.CharField(
            max_length=7,  # для HEX кода (#RRGGBB)
            default='#fffff',  # белый цвет по умолчанию
            verbose_name=_('Color'),
            help_text=_('Color code in HEX format (e.g., #28a745)')
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return self.name

    def delete(self, *args, **kwargs):
        """
        Проверка на использование статуса в задачах

        Возбуждает ProtectedError если статус используется хотя бы одной задачей
        """
        if self.task_set.exists():
            raise ProtectedError("Cannot delete status because it is in use",
                                 self.task_set.all())

        super().delete(*args, **kwargs)

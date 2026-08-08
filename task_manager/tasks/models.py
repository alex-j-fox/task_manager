from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator, validate_image_file_extension
from django.contrib.auth import get_user_model

User = get_user_model()


def user_directory_path(instance, filename):
    """Организация файлов по пользователям и типам"""
    # Файл будет загружен в media/user_<id>/<model_name>/<filename>
    return f'user_{instance.author.id}/{instance._meta.model_name}s/{filename}'


def image_upload_path(instance, filename):
    """Путь для изображений"""
    return f'user_{instance.author.id}/images/{filename}'


def video_upload_path(instance, filename):
    """Путь для видео"""
    return f'user_{instance.author.id}/videos/{filename}'


def file_upload_path(instance, filename):
    """Путь для файлов"""
    return f'user_{instance.author.id}/files/{filename}'


class Task(models.Model):
    name = models.CharField(verbose_name=_('Title'), unique=True)
    code = models.CharField(verbose_name=_('Code'), null=True, blank=True)
    description = models.TextField(verbose_name=_('Description'))
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.ForeignKey('statuses.Status',
                               on_delete=models.PROTECT,
                               verbose_name=_('Status'))
    author = models.ForeignKey('users.User',
                               on_delete=models.PROTECT,
                               verbose_name=_('Author'),
                               related_name='author')
    executor = models.ForeignKey('users.User',
                                 on_delete=models.PROTECT,
                                 verbose_name=_('Executor'),
                                 related_name='executor',
                                 null=True,
                                 blank=True)
    labels = models.ManyToManyField('labels.Label',
                                    verbose_name=_('Labels'),
                                    blank=True)

    # Основные поля для файлов
    image = models.ImageField(
        _('Image'),
        upload_to=image_upload_path,
        null=True,
        blank=True,
        validators=[validate_image_file_extension],
        help_text=_('Upload an image (JPG, PNG, GIF, WEBP)')
    )

    video = models.FileField(
        _('Video'),
        upload_to=video_upload_path,
        null=True,
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'avi', 'webm'])],
        help_text=_('Upload a video (MP4, MOV, AVI, WEBM)')
    )

    attachment = models.FileField(
        _('Attachment'),
        upload_to=file_upload_path,
        null=True,
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'txt'])],
        help_text=_('Upload a file (PDF, DOC, TXT)')
    )

    # Дополнительные поля для хранения информации о файлах
    file_size = models.PositiveIntegerField(_('File size (bytes)'), null=True, blank=True)

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        """Возвращает URL изображения"""
        if self.image:
            return self.image.url
        return None

    @property
    def video_url(self):
        """Возвращает URL видео"""
        if self.video:
            return self.video.url
        return None

    @property
    def attachment_url(self):
        """Возвращает URL файла"""
        if self.attachment:
            return self.attachment.url
        return None

    @property
    def file_extension(self):
        """Возвращает расширение файла"""
        if self.attachment:
            return self.attachment.name.split('.')[-1].upper()
        return None

    def save(self, *args, **kwargs):
        """Переопределяем save для дополнительной логики"""
        # Сохраняем размер файла при создании
        if self.attachment and not self.file_size:
            self.file_size = self.attachment.size
        # Сохраняем перенос строк в описании при создании
        if self.description:
            self.description = self.description.replace('\r\n', '\n').replace('\r', '\n')
        super().save(*args, **kwargs)
        # Если код еще не установлен
        if not self.code:
            # Генерируем код
            self.code = f"TASK-{self.id:04d}"
            # Сохраняем с кодом (без рекурсии)
            super().save(update_fields=['code'])


"""
class Comment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    name = models.CharField(max_length=80)
    email = models.EmailField()
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)
        class Meta:
            ordering = ['created']
            indexes = [
            models.Index(fields=['created']),
            ]
    def __str__(self):
        return f'Comment by {self.name} on {self.post}' """

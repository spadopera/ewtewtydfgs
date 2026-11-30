from django.conf import settings
from django.db import models
from django.urls import reverse


class TaskQuerySet(models.QuerySet):
    def of(self, user):
        return self.filter(owner=user)

    def with_status(self, status):
        return self.filter(status=status) if status else self


class Task(models.Model):
    STATUS_TODO = 'todo'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_DONE = 'done'
    STATUS_CHOICES = [
        (STATUS_TODO, 'Новая'),
        (STATUS_IN_PROGRESS, 'В работе'),
        (STATUS_DONE, 'Выполнена'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks', verbose_name='владелец')
    title = models.CharField('название', max_length=150)
    description = models.TextField('описание', blank=True)
    status = models.CharField('статус', max_length=11, choices=STATUS_CHOICES, default=STATUS_TODO)
    created_at = models.DateTimeField('создана', auto_now_add=True)
    updated_at = models.DateTimeField('изменена', auto_now=True)

    objects = TaskQuerySet.as_manager()

    class Meta:
        ordering = ('-created_at', '-id')
        verbose_name = 'задача'
        verbose_name_plural = 'задачи'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('tasks:detail', args=[self.pk])

    @classmethod
    def status_codes(cls):
        return [code for code, _ in cls.STATUS_CHOICES]

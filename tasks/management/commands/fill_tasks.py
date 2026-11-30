from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from tasks.models import Task

PLAN = [
    ('Прочитать конспект по SQL', 'done'),
    ('Сдать лабораторную по сетям', 'done'),
    ('Записаться в библиотеку', 'done'),
    ('Сделать презентацию по экономике', 'done'),
    ('Выучить команды Git', 'done'),
    ('Оформить титульный лист отчёта', 'done'),
    ('Разобрать классовые представления Django', 'in_progress'),
    ('Подготовиться к зачёту по английскому', 'in_progress'),
    ('Сверстать макет страницы портфолио', 'in_progress'),
    ('Пройти курс по тестированию', 'todo'),
    ('Купить флешку для сдачи проекта', 'todo'),
    ('Записать видео защиты практики', 'todo'),
]


class Command(BaseCommand):
    help = 'Заполняет базу учебными пользователями и задачами'

    def add_arguments(self, parser):
        parser.add_argument('--password', required=True, help='пароль для admin, varvara и guest')

    def handle(self, *args, **options):
        password = options['password']
        if len(password) < 6:
            raise CommandError('Пароль должен быть не короче 6 символов')
        accounts = {
            'admin': {'is_staff': True, 'is_superuser': True},
            'varvara': {'first_name': 'Варвара'},
            'guest': {'first_name': 'Гость'},
        }
        users = {}
        for username, extra in accounts.items():
            user, _ = User.objects.update_or_create(username=username, defaults=extra)
            user.set_password(password)
            user.save()
            users[username] = user
        Task.objects.filter(owner__in=users.values()).delete()
        now = timezone.now()
        for index, (title, status) in enumerate(PLAN):
            task = Task.objects.create(
                owner=users['varvara'],
                title=title,
                status=status,
                description='Пункт учебного плана на неделю практики.',
            )
            stamp = now - timedelta(days=6) + timedelta(hours=11 * index)
            Task.objects.filter(pk=task.pk).update(created_at=stamp, updated_at=stamp)
        Task.objects.create(owner=users['guest'], title='Личная задача гостя', description='Не должна быть видна другим.')
        self.stdout.write(self.style.SUCCESS('Создано: admin, varvara (12 задач), guest (1 задача)'))

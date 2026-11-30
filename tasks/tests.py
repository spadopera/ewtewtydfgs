from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskManagerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user('owner', password='secret-pass-1')
        cls.stranger = User.objects.create_user('stranger', password='secret-pass-2')
        statuses = ['todo'] * 3 + ['in_progress'] * 3 + ['done'] * 6
        cls.tasks = [Task.objects.create(owner=cls.owner, title=f'Пункт {n}', status=s) for n, s in enumerate(statuses)]
        cls.alien = Task.objects.create(owner=cls.stranger, title='Секретная задача')

    def setUp(self):
        self.client.force_login(self.owner)

    def test_login_required_everywhere(self):
        self.client.logout()
        pk = self.tasks[0].pk
        for url in [reverse('tasks:list'), reverse('tasks:create'), reverse('tasks:detail', args=[pk]),
                    reverse('tasks:update', args=[pk]), reverse('tasks:delete', args=[pk])]:
            self.assertRedirects(self.client.get(url), reverse('login') + '?next=' + url)

    def test_only_own_tasks_in_list(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertNotContains(response, 'Секретная задача')
        self.assertEqual(response.context['paginator'].count, 12)

    def test_newest_first(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.context['object_list'][0], self.tasks[-1])

    def test_three_pages(self):
        counts = [len(self.client.get(reverse('tasks:list'), {'page': n}).context['object_list']) for n in (1, 2, 3)]
        self.assertEqual(counts, [5, 5, 2])

    def test_filter_keeps_status_in_pager(self):
        response = self.client.get(reverse('tasks:list'), {'status': 'done'})
        self.assertEqual(response.context['paginator'].count, 6)
        self.assertContains(response, 'status=done&amp;page=2')

    def test_unknown_status_shows_all(self):
        response = self.client.get(reverse('tasks:list'), {'status': 'archive'})
        self.assertEqual(response.context['paginator'].count, 12)

    def test_progress_percent(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.context['progress'], 50)

    def test_create_sets_owner(self):
        response = self.client.post(reverse('tasks:create'), {'title': 'Новая', 'description': '', 'status': 'todo', 'owner': self.stranger.pk})
        self.assertRedirects(response, reverse('tasks:list'))
        self.assertEqual(Task.objects.get(title='Новая').owner, self.owner)

    def test_bad_forms_are_rejected(self):
        for data in ({'title': '   ', 'status': 'todo'}, {'title': 'я' * 151, 'status': 'todo'}, {'title': 'Ок', 'status': 'later'}):
            response = self.client.post(reverse('tasks:create'), data)
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context['form'].errors)
        self.assertEqual(Task.objects.count(), 13)

    def test_edit_keeps_owner(self):
        task = self.tasks[0]
        self.client.post(reverse('tasks:update', args=[task.pk]), {'title': 'Изменено', 'status': 'done', 'owner': self.stranger.pk})
        task.refresh_from_db()
        self.assertEqual((task.title, task.status, task.owner), ('Изменено', 'done', self.owner))

    def test_alien_task_is_hidden(self):
        pk = self.alien.pk
        self.assertEqual(self.client.get(reverse('tasks:detail', args=[pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('tasks:update', args=[pk]), {'title': 'x', 'status': 'done'}).status_code, 404)
        self.assertEqual(self.client.post(reverse('tasks:delete', args=[pk])).status_code, 404)
        self.assertTrue(Task.objects.filter(pk=pk, title='Секретная задача').exists())

    def test_delete_needs_confirmation(self):
        task = self.tasks[1]
        self.client.get(reverse('tasks:delete', args=[task.pk]))
        self.assertTrue(Task.objects.filter(pk=task.pk).exists())
        self.client.post(reverse('tasks:delete', args=[task.pk]))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

    def test_logout_by_post_only(self):
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.client.post(reverse('logout'))
        self.assertEqual(self.client.get(reverse('tasks:list')).status_code, 302)

    def test_empty_list_message(self):
        self.client.force_login(User.objects.create_user('empty', password='secret-pass-3'))
        self.assertContains(self.client.get(reverse('tasks:list')), 'Здесь пока пусто')

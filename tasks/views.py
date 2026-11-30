from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import TaskForm
from .models import Task


class OwnTasksMixin(LoginRequiredMixin):
    model = Task

    def get_queryset(self):
        return Task.objects.of(self.request.user)


class TaskListView(OwnTasksMixin, ListView):
    template_name = 'tasks/task_list.html'
    paginate_by = 5

    def selected_status(self):
        value = self.request.GET.get('status', '')
        return value if value in Task.status_codes() else ''

    def get_queryset(self):
        return super().get_queryset().with_status(self.selected_status())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        own = Task.objects.of(self.request.user)
        total = own.count()
        done = own.filter(status=Task.STATUS_DONE).count()
        context['selected_status'] = self.selected_status()
        context['status_choices'] = Task.STATUS_CHOICES
        context['total'] = total
        context['done'] = done
        context['progress'] = round(done * 100 / total) if total else 0
        return context


class TaskDetailView(OwnTasksMixin, DetailView):
    template_name = 'tasks/task_detail.html'


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('tasks:list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class TaskUpdateView(OwnTasksMixin, UpdateView):
    form_class = TaskForm
    template_name = 'tasks/task_form.html'


class TaskDeleteView(OwnTasksMixin, DeleteView):
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('tasks:list')

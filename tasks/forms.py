from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ('title', 'description', 'status')
        labels = {
            'title': 'Что нужно сделать',
            'description': 'Подробности',
            'status': 'Статус',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Например, повторить тему по базам данных', 'maxlength': 150}),
            'description': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Шаги, сроки, ссылки на материалы'}),
            'status': forms.RadioSelect,
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('Название не может состоять только из пробелов.')
        return title

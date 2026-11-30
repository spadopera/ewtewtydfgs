# Планер задач

Учебная практика УП.09.01, Закирова Варвара Михайловна, группа ИС-24/11.

Монолитное веб-приложение на Django 5.2: личный список задач со статусами «Новая», «В работе» и «Выполнена», фильтром по статусу и постраничным выводом по 5 задач. Учётные записи создаёт администратор.

## Запуск

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py fill_tasks --password=ВАШ_ПАРОЛЬ
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/ , админка: http://127.0.0.1:8000/admin/

Команда fill_tasks создаёт пользователей admin (администратор), varvara (12 задач) и guest (1 задача) с указанным паролем.

## Тесты

```
python manage.py test tasks
```

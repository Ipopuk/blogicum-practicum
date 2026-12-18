# Блогикум

Учебный проект на Django: публикации с изображениями, профили пользователей,
комментарии, пагинация, регистрация и проверка прав автора.

## Запуск

Python 3.12. Из корня репозитория:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe blogicum\manage.py migrate
.\venv\Scripts\python.exe blogicum\manage.py runserver
```

Почта сохраняется в `blogicum/sent_emails/`. Медиафайлы — в `blogicum/media/`.
Владелец видит свои отложенные и скрытые публикации; остальные посетители —
только опубликованные записи с наступившей датой и открытой категорией.

## Проверка

```powershell
.\venv\Scripts\python.exe -m pytest
.\venv\Scripts\python.exe -m flake8 blogicum
```

Локально прошли все 26 тестов и flake8. Шаблоны из заготовки сохранены без изменений.

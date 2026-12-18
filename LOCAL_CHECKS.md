# «Блогикум», финальная версия

Добавлены формы постов и комментариев, авторизация и регистрация, профиль,
проверки владения, изображения, пагинация по 10 записей, подсчёт комментариев,
кастомные ошибки 403/404/500 и файловый почтовый бэкенд. Статические страницы
переведены на TemplateView. Шаблоны скопированы из заготовки без изменений.

Python 3.12.12, зависимости установлены из исходного requirements.txt.
Все 26 тестов проекта прошли; flake8 без замечаний.

```powershell
.\venv\Scripts\python.exe -m pytest
.\venv\Scripts\python.exe -m flake8 blogicum
.\venv\Scripts\python.exe blogicum\manage.py migrate
.\venv\Scripts\python.exe blogicum\manage.py runserver
```

Старые шаблоны находятся в templates-part2-backup вне Django-проекта.
Почта сохраняется в sent_emails/; реальный почтовый сервер не используется.

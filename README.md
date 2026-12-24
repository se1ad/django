# Конспект · Блог на Django

**Амелякин Михаил Иванович · ДЭ 23-24 · 3-й курс**  
Методы и средства проектирования · Фуллстек-разработка  
[se1ad/django](https://github.com/se1ad/django)

В блоге собраны заметки о разработке веб-приложений. Каждый этап работы содержит код и отчёт с контрольными вопросами.

## Запуск в Windows

```powershell
git clone https://github.com/se1ad/django.git
cd django
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Откройте [главную страницу](http://127.0.0.1:8000/). Остановить сервер можно сочетанием Ctrl+C. Для входа в административную панель выполните в папке проекта `.\.venv\Scripts\python.exe manage.py createsuperuser`.

## Практические работы

| ПЗ | Отчёт | Как проверить |
|---|---|---|
| 3 | [Проект Django и три страницы](docs/reports/pz03.md) | Откройте /, /blog/ и /about/. Для каждого адреса сервер возвращает свой текст и код 200. |
| 4 | [Наследование шаблонов](docs/reports/pz04.md) | Сравните заголовки трёх страниц. Навигация и подвал совпадают, а основной текст меняется. |
| 5 | [Статика и общее меню](docs/reports/pz05.md) | Откройте /static/css/styles.css и найдите в файле правила для ссылок. Меню подключено в одном месте через include. |
| 6 | [Модель Post и административная панель](docs/reports/pz06.md) | Снимите флажок публикации в админке. Запись пропадёт из ленты, но останется в базе. |

## Источник

Для проекта адаптированы код и учебные материалы [Fwor1d/django](https://github.com/Fwor1d/django/tree/047cff47edd5a1e1ef0334991fce42c6ec6fc269). Условия использования приведены в [лицензии MIT](LICENSE).

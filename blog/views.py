from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Конспект</h1><p>Цели курса — освоить маршруты, шаблоны, ORM, формы и авторизацию.</p>"
                        '<a href="/blog/">Блог</a> · <a href="/about/">О проекте</a>')


def post_list(request):
    return HttpResponse('<h1>Публикации</h1><a href="/">Главная</a>')


def about(request):
    return HttpResponse('<h1>О проекте</h1><p>Амелякин Михаил Иванович · ДЭ 23-24 · 3-й курс · Фуллстек-разработка</p><a href="/">Главная</a>')

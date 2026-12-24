from django.shortcuts import render


def home(request):
    goals = ["Маршруты", "Шаблоны", "Работа с ORM", "Проверка форм", "Авторизация"]
    return render(request, "blog/home.html", {"goals": goals})


def post_list(request):
    return render(request, "blog/post_list.html", {"posts": ["Знакомство с Django", "Шаблоны"]})


def about(request):
    return render(request, "blog/about.html")

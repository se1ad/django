from django.shortcuts import render, get_object_or_404
from .models import Post


def home(request):
    goals = ["Маршруты", "Шаблоны", "Работа с ORM", "Проверка форм", "Авторизация"]
    return render(request, "blog/home.html", {"goals": goals})


def post_list(request):
    return render(request, "blog/post_list.html", {"posts": Post.objects.filter(is_published=True)})


def about(request):
    return render(request, "blog/about.html")


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk, is_published=True)
    return render(request, "blog/post_detail.html", {"post": post})

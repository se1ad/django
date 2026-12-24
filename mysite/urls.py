from django.contrib import admin
from blog.views import signup
from django.urls import include, path

urlpatterns = [
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/signup/", signup, name="signup"),
    path("admin/", admin.site.urls),
    path("university/", include("university.urls")),
    path("", include("blog.urls")),
]

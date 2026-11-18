from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # admin panel
    path("admin/", admin.site.urls),
    # built-in login and logout views (login/, logout/)
    path("accounts/", include("django.contrib.auth.urls")),
    # all game pages live in the puzzles app
    path("", include("puzzles.urls")),
]
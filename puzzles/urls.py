from django.urls import path
from . import views

# URL routes for the puzzles app
urlpatterns = [
    # level map
    path("", views.home, name="home"),
    # puzzle screen
    path("seating/<int:pk>/", views.seating_detail, name="seating_detail"),
    # answer-checking endpoint used by the JavaScript
    path("seating/<int:pk>/check/", views.check_answer, name="check_answer"),
]
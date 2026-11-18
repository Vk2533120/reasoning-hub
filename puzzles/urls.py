from django.urls import path
from . import views

# URL routes for the puzzles app
urlpatterns = [
    # sign-up page
    path("register/", views.register, name="register"),
    # home page with the category cards
    path("", views.home, name="home"),
    # progress dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
    # list of problems in one category
    path("category/<slug:slug>/", views.category_detail, name="category_detail"),
    # seating puzzle screen and its answer-checking endpoint
    path("seating/<int:pk>/", views.seating_detail, name="seating_detail"),
    path("seating/<int:pk>/check/", views.check_answer, name="check_answer"),
    # multiple-choice question screen and its answer-checking endpoint
    path("question/<int:pk>/", views.question_detail, name="question_detail"),
    path("question/<int:pk>/check/", views.check_question, name="check_question"),
]
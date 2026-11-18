import json
import random

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Attempt, Category, Puzzle, Question, QuestionAttempt
from .progress import build_dashboard, puzzle_mistakes, question_mistakes, stars_for
from .validators import validate_arrangement


def register(request):
    """Sign-up page: creates a new user and logs them in."""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # log the new user in straight away
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def home(request):
    """Home page: one card per reasoning category."""
    categories = Category.objects.all()
    return render(request, "puzzles/home.html", {"categories": categories})


@login_required
def dashboard(request):
    """Progress dashboard: solved counts, stars, accuracy and a continue button."""
    return render(request, "puzzles/dashboard.html", build_dashboard(request.user))


@login_required
def category_detail(request, slug):
    """Lists the problems inside one category."""
    category = get_object_or_404(Category, slug=slug)

    # seating categories hold puzzles, the others hold questions
    if category.kind == "seating":
        items = category.puzzles.all()
    else:
        items = category.questions.all()

    return render(request, "puzzles/category.html", {"category": category, "items": items})


@login_required
def seating_detail(request, pk):
    """The puzzle screen with clues, seats and name chips."""
    puzzle = get_object_or_404(Puzzle, pk=pk)

    # shuffle the names so the starting order never gives hints
    people = list(puzzle.people)
    random.shuffle(people)

    # next puzzle inside the same category, for the "Next" button
    next_puzzle = Puzzle.objects.filter(category=puzzle.category, order__gt=puzzle.order).first()

    # where the "back" button goes after the last puzzle
    if puzzle.category:
        back_url = reverse("category_detail", args=[puzzle.category.slug])
    else:
        back_url = reverse("home")

    context = {
        "puzzle": puzzle,
        "clues": puzzle.clues.all(),
        "people": people,
        "seats": range(1, len(people) + 1),
        "next_puzzle": next_puzzle,
        "back_url": back_url,
    }
    return render(request, "puzzles/seating.html", context)


@login_required
@require_POST
def check_answer(request, pk):
    """Receives the player's arrangement as JSON and says if it is right."""
    puzzle = get_object_or_404(Puzzle, pk=pk)

    # read the arrangement from the request body
    try:
        data = json.loads(request.body)
        arrangement = data["arrangement"]
    except (ValueError, KeyError):
        return JsonResponse({"error": "Invalid data"}, status=400)

    is_correct, failed_ids = validate_arrangement(puzzle, arrangement)

    # save the attempt for the logged-in user
    Attempt.objects.create(
        user=request.user,
        puzzle=puzzle,
        arrangement=arrangement,
        is_correct=is_correct,
    )

    response = {"correct": is_correct, "failed_clue_ids": failed_ids}

    # stars are worked out on the server from the saved attempts
    if is_correct:
        mistakes = puzzle_mistakes(request.user, puzzle)
        response["mistakes"] = mistakes
        response["stars"] = stars_for(mistakes)

    return JsonResponse(response)


@login_required
def question_detail(request, pk):
    """Shows one multiple-choice question."""
    question = get_object_or_404(Question, pk=pk)
    category = question.category

    # next question inside the same category
    next_question = Question.objects.filter(category=category, order__gt=question.order).first()

    context = {
        "question": question,
        "category": category,
        "total": category.questions.count(),
        "next_question": next_question,
    }
    return render(request, "puzzles/question.html", context)


@login_required
@require_POST
def check_question(request, pk):
    """Checks the selected option for a multiple-choice question."""
    question = get_object_or_404(Question, pk=pk)

    # read the selected option number from the request body
    try:
        selected = int(json.loads(request.body)["selected"])
    except (ValueError, KeyError, TypeError):
        return JsonResponse({"error": "Invalid data"}, status=400)

    # the option number must exist
    if selected not in range(len(question.options)):
        return JsonResponse({"error": "Invalid option"}, status=400)

    is_correct = selected == question.correct_index

    # save the attempt for the logged-in user
    QuestionAttempt.objects.create(
        user=request.user,
        question=question,
        selected_index=selected,
        is_correct=is_correct,
    )

    # only reveal the explanation and stars once the player gets it right
    response = {"correct": is_correct, "explanation": question.explanation if is_correct else ""}
    if is_correct:
        response["stars"] = stars_for(question_mistakes(request.user, question))

    return JsonResponse(response)
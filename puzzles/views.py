import json
import random

from django.contrib.auth.decorators import login_required  # noqa: F401 (for later)
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import Puzzle, Attempt
from .validators import validate_arrangement


def home(request):
    """Level map: shows every puzzle as a card."""
    puzzles = Puzzle.objects.all()
    return render(request, "puzzles/home.html", {"puzzles": puzzles})


def seating_detail(request, pk):
    """The puzzle screen with clues, seats and name chips."""
    puzzle = get_object_or_404(Puzzle, pk=pk)

    # shuffle the names so the starting order never gives hints
    people = list(puzzle.people)
    random.shuffle(people)

    # find the next puzzle for the "Next" button
    next_puzzle = Puzzle.objects.filter(order__gt=puzzle.order).first()

    context = {
        "puzzle": puzzle,
        "clues": puzzle.clues.all(),
        "people": people,
        "seats": range(1, len(people) + 1),
        "next_puzzle": next_puzzle,
    }
    return render(request, "puzzles/seating.html", context)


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

    # save the attempt (user stays empty until we add login)
    Attempt.objects.create(
        user=request.user if request.user.is_authenticated else None,
        puzzle=puzzle,
        arrangement=arrangement,
        is_correct=is_correct,
    )

    return JsonResponse({"correct": is_correct, "failed_clue_ids": failed_ids})
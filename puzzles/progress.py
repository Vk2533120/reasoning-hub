from django.urls import reverse

from .models import Attempt, Category, QuestionAttempt


def stars_for(mistakes):
    """3 stars for no mistakes, 2 for one or two mistakes, 1 for more."""
    if mistakes == 0:
        return 3
    if mistakes <= 2:
        return 2
    return 1


def solved_map(rows):
    """Turn (item_id, is_correct) rows, oldest first, into {item_id: mistakes before the first correct answer}.

    An item only appears in the result once it has been solved.
    """
    solved = {}
    wrong = {}
    for item_id, is_correct in rows:
        # ignore anything that happens after the first correct answer
        if item_id in solved:
            continue
        if is_correct:
            solved[item_id] = wrong.get(item_id, 0)
        else:
            wrong[item_id] = wrong.get(item_id, 0) + 1
    return solved


def _puzzle_rows(user):
    """All seating attempts of a user as (puzzle_id, is_correct), oldest first."""
    return (
        Attempt.objects.filter(user=user)
        .order_by("created_at", "id")
        .values_list("puzzle_id", "is_correct")
    )


def _question_rows(user):
    """All multiple-choice attempts of a user as (question_id, is_correct), oldest first."""
    return (
        QuestionAttempt.objects.filter(user=user)
        .order_by("created_at", "id")
        .values_list("question_id", "is_correct")
    )


def puzzle_mistakes(user, puzzle):
    """Mistakes the user made before first solving this puzzle (None if not solved)."""
    rows = (
        Attempt.objects.filter(user=user, puzzle=puzzle)
        .order_by("created_at", "id")
        .values_list("puzzle_id", "is_correct")
    )
    return solved_map(rows).get(puzzle.id)


def question_mistakes(user, question):
    """Mistakes the user made before first solving this question (None if not solved)."""
    rows = (
        QuestionAttempt.objects.filter(user=user, question=question)
        .order_by("created_at", "id")
        .values_list("question_id", "is_correct")
    )
    return solved_map(rows).get(question.id)


def build_dashboard(user):
    """Collect everything the dashboard page needs for one user."""
    puzzle_solved = solved_map(_puzzle_rows(user))
    question_solved = solved_map(_question_rows(user))

    # one row per category with solved count, stars and the next unsolved problem
    rows = []
    for category in Category.objects.all():
        if category.kind == "seating":
            items = list(category.puzzles.all())
            solved = puzzle_solved
            url_name = "seating_detail"
        else:
            items = list(category.questions.all())
            solved = question_solved
            url_name = "question_detail"

        done = [item for item in items if item.id in solved]
        first_open = next((item for item in items if item.id not in solved), None)
        rows.append({
            "category": category,
            "total": len(items),
            "solved": len(done),
            "percent": round(len(done) * 100 / len(items)) if items else 0,
            "stars": sum(stars_for(solved[item.id]) for item in done),
            "max_stars": len(items) * 3,
            "next_url": reverse(url_name, args=[first_open.pk]) if first_open else None,
        })

    # overall numbers
    total_items = sum(r["total"] for r in rows)
    solved_items = sum(r["solved"] for r in rows)
    attempts = Attempt.objects.filter(user=user).count() + QuestionAttempt.objects.filter(user=user).count()
    correct = (
        Attempt.objects.filter(user=user, is_correct=True).count()
        + QuestionAttempt.objects.filter(user=user, is_correct=True).count()
    )

    # latest attempt decides which category "Continue" should open
    last_puzzle = Attempt.objects.filter(user=user).select_related("puzzle").order_by("-created_at", "-id").first()
    last_question = QuestionAttempt.objects.filter(user=user).select_related("question").order_by("-created_at", "-id").first()
    last = max([a for a in (last_puzzle, last_question) if a], key=lambda a: a.created_at, default=None)

    last_category_id = None
    if isinstance(last, Attempt):
        last_category_id = last.puzzle.category_id
    elif last is not None:
        last_category_id = last.question.category_id

    # prefer the category of the latest attempt, otherwise the first category with unsolved problems
    target = next((r for r in rows if r["category"].id == last_category_id and r["next_url"]), None)
    if target is None:
        target = next((r for r in rows if r["next_url"]), None)

    # the 8 most recent attempts of both kinds, newest first
    recent = []
    for a in Attempt.objects.filter(user=user).select_related("puzzle__category").order_by("-created_at")[:8]:
        name = a.puzzle.category.name if a.puzzle.category else "Seating"
        recent.append({"label": f"{name} · {a.puzzle.title}", "correct": a.is_correct, "when": a.created_at})
    for a in QuestionAttempt.objects.filter(user=user).select_related("question__category").order_by("-created_at")[:8]:
        recent.append({
            "label": f"{a.question.category.name} · Question {a.question.order}",
            "correct": a.is_correct,
            "when": a.created_at,
        })
    recent.sort(key=lambda r: r["when"], reverse=True)

    return {
        "rows": rows,
        "total_items": total_items,
        "solved_items": solved_items,
        "stars": sum(r["stars"] for r in rows),
        "max_stars": sum(r["max_stars"] for r in rows),
        "attempts": attempts,
        "accuracy": round(correct * 100 / attempts) if attempts else None,
        "continue_url": target["next_url"] if target else None,
        "continue_name": target["category"].name if target else "",
        "recent": recent[:8],
    }
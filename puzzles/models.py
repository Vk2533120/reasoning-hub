from django.conf import settings
from django.db import models


class Puzzle(models.Model):
    """One seating-arrangement question."""

    title = models.CharField(max_length=200)
    description = models.TextField()  # the story shown above the seats
    people = models.JSONField()  # e.g. ["Arun", "Bala", "Charan"]
    order = models.PositiveIntegerField(unique=True)  # puzzle 1, 2, 3...
    difficulty = models.CharField(
        max_length=10,
        choices=[("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")],
        default="easy",
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.order}. {self.title}"


class Clue(models.Model):
    """One clue that belongs to a puzzle."""

    CLUE_TYPES = [
        ("next_to", "A sits next to B"),
        ("not_next_to", "A does not sit next to B"),
        ("left_of", "A is somewhere to the left of B"),
        ("immediately_left_of", "A sits immediately left of B"),
        ("between", "A sits between B and C"),
        ("at_position", "A sits at seat number (index starts at 0)"),
        ("at_end", "A sits at one of the two ends"),
        ("not_at_end", "A does not sit at either end"),
    ]

    puzzle = models.ForeignKey(Puzzle, related_name="clues", on_delete=models.CASCADE)
    text = models.CharField(max_length=300)  # shown to the player
    clue_type = models.CharField(max_length=30, choices=CLUE_TYPES)
    params = models.JSONField()  # e.g. {"a": "Arun", "b": "Bala"}

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.text


class Attempt(models.Model):
    """Every time a player submits an arrangement."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    puzzle = models.ForeignKey(Puzzle, on_delete=models.CASCADE)
    arrangement = models.JSONField()
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
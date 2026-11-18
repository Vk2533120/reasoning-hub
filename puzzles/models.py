from django.conf import settings
from django.db import models


class Category(models.Model):
    """A reasoning category such as Seating Arrangement or Number Series."""

    KINDS = [
        ("seating", "Seating (drag and drop)"),
        ("mcq", "Multiple choice"),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)  # used in the URL
    kind = models.CharField(max_length=10, choices=KINDS, default="mcq")
    icon = models.CharField(max_length=10, default="🧩")
    description = models.CharField(max_length=300, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def item_count(self):
        """How many problems this category has."""
        if self.kind == "seating":
            return self.puzzles.count()
        return self.questions.count()


class Puzzle(models.Model):
    """One seating-arrangement question."""

    # null=True so the puzzles we already created keep working until we attach them
    category = models.ForeignKey(
        Category, related_name="puzzles", null=True, blank=True, on_delete=models.SET_NULL
    )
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


class Question(models.Model):
    """A multiple-choice problem (blood relations, number series, direction sense)."""

    category = models.ForeignKey(Category, related_name="questions", on_delete=models.CASCADE)
    order = models.PositiveIntegerField()  # position inside its category
    difficulty = models.CharField(
        max_length=10,
        choices=[("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")],
        default="easy",
    )
    text = models.TextField()
    options = models.JSONField()  # list of 4 answer strings
    correct_index = models.PositiveSmallIntegerField()  # 0 to 3
    explanation = models.TextField(blank=True)  # shown after a correct answer

    class Meta:
        ordering = ["order"]
        unique_together = ("category", "order")

    @property
    def title(self):
        """Used by the category page so puzzles and questions look the same."""
        return f"Question {self.order}"

    def __str__(self):
        return f"{self.category.name} #{self.order}"


class Attempt(models.Model):
    """Every time a player submits a seating arrangement."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    puzzle = models.ForeignKey(Puzzle, on_delete=models.CASCADE)
    arrangement = models.JSONField()
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)


class QuestionAttempt(models.Model):
    """Every time a player answers a multiple-choice question."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_index = models.PositiveSmallIntegerField()
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
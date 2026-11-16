from django.contrib import admin
from .models import Puzzle, Clue, Attempt


class ClueInline(admin.TabularInline):
    """Lets us edit clues on the same page as the puzzle."""

    model = Clue
    extra = 1


@admin.register(Puzzle)
class PuzzleAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "difficulty")
    inlines = [ClueInline]


admin.site.register(Attempt)
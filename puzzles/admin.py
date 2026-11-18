from django.contrib import admin
from .models import Category, Puzzle, Clue, Question, Attempt, QuestionAttempt


class ClueInline(admin.TabularInline):
    """Lets us edit clues on the same page as the puzzle."""

    model = Clue
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("order", "name", "kind")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Puzzle)
class PuzzleAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "category", "difficulty")
    list_filter = ("category", "difficulty")
    inlines = [ClueInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("category", "order", "difficulty", "text")
    list_filter = ("category", "difficulty")


admin.site.register(Attempt)
admin.site.register(QuestionAttempt)
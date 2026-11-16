from django.core.management.base import BaseCommand

from puzzles.models import Puzzle, Clue
from puzzles.validators import count_solutions

# Each puzzle: order, title, difficulty, story, people, clues as (text, type, params)
PUZZLES = [
    {
        "order": 1,
        "title": "Four Friends on a Bench",
        "difficulty": "easy",
        "description": "Four friends sit in a row on a bench, facing the front. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya"],
        "clues": [
            ("Arun sits at the left end.", "at_position", {"a": "Arun", "index": 0}),
            ("Bala sits at the right end.", "at_position", {"a": "Bala", "index": 3}),
            ("Charan sits immediately to the left of Divya.", "immediately_left_of", {"a": "Charan", "b": "Divya"}),
        ],
    },
    {
        "order": 2,
        "title": "Five in a Row",
        "difficulty": "easy",
        "description": "Five colleagues sit in a row at a cinema, facing the screen. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan"],
        "clues": [
            ("Charan sits at the left end.", "at_position", {"a": "Charan", "index": 0}),
            ("Arun sits immediately to the left of Bala.", "immediately_left_of", {"a": "Arun", "b": "Bala"}),
            ("Elan sits between Bala and Divya.", "between", {"a": "Elan", "b": "Bala", "c": "Divya"}),
            ("Divya sits at one of the two ends.", "at_end", {"a": "Divya"}),
        ],
    },
    {
        "order": 3,
        "title": "The Six-Seater Sofa",
        "difficulty": "medium",
        "description": "Six cousins sit on a long sofa, facing the TV. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid"],
        "clues": [
            ("Farid sits at the left end.", "at_position", {"a": "Farid", "index": 0}),
            ("Arun sits next to Bala.", "next_to", {"a": "Arun", "b": "Bala"}),
            ("Arun does not sit next to Farid.", "not_next_to", {"a": "Arun", "b": "Farid"}),
            ("Charan sits immediately to the left of Elan.", "immediately_left_of", {"a": "Charan", "b": "Elan"}),
            ("Bala sits somewhere to the left of Charan.", "left_of", {"a": "Bala", "b": "Charan"}),
            ("Divya sits between Elan and Arun.", "between", {"a": "Divya", "b": "Elan", "c": "Arun"}),
        ],
    },

        {
        "order": 4,
        "title": "Back Row of the Bus",
        "difficulty": "easy",
        "description": "Five friends sit in the back row of a bus, facing forward. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan"],
        "clues": [
            ("Elan sits somewhere to the left of Divya.", "left_of", {"a": "Elan", "b": "Divya"}),
            ("Arun sits somewhere to the left of Divya.", "left_of", {"a": "Arun", "b": "Divya"}),
            ("Arun does not sit next to Elan.", "not_next_to", {"a": "Arun", "b": "Elan"}),
            ("Divya does not sit next to Charan.", "not_next_to", {"a": "Divya", "b": "Charan"}),
            ("Arun sits between Elan and Charan.", "between", {"a": "Arun", "b": "Elan", "c": "Charan"}),
        ],
    },
    {
        "order": 5,
        "title": "Class Photo Day",
        "difficulty": "medium",
        "description": "Six students stand in a row for a class photo, facing the camera. Seat 1 is the leftmost position.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid"],
        "clues": [
            ("Elan does not sit next to Farid.", "not_next_to", {"a": "Elan", "b": "Farid"}),
            ("Divya sits immediately to the left of Bala.", "immediately_left_of", {"a": "Divya", "b": "Bala"}),
            ("Arun sits at one of the two ends.", "at_end", {"a": "Arun"}),
            ("Divya sits between Bala and Charan.", "between", {"a": "Divya", "b": "Bala", "c": "Charan"}),
            ("Elan sits between Farid and Bala.", "between", {"a": "Elan", "b": "Farid", "c": "Bala"}),
            ("Arun does not sit next to Bala.", "not_next_to", {"a": "Arun", "b": "Bala"}),
        ],
    },
    {
        "order": 6,
        "title": "The Library Bench",
        "difficulty": "medium",
        "description": "Six classmates share a long bench in the library, facing the shelves. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid"],
        "clues": [
            ("Charan sits next to Divya.", "next_to", {"a": "Charan", "b": "Divya"}),
            ("Farid does not sit at either end.", "not_at_end", {"a": "Farid"}),
            ("Arun sits next to Charan.", "next_to", {"a": "Arun", "b": "Charan"}),
            ("Charan sits between Farid and Arun.", "between", {"a": "Charan", "b": "Farid", "c": "Arun"}),
            ("Divya sits somewhere to the left of Elan.", "left_of", {"a": "Divya", "b": "Elan"}),
            ("Bala sits between Elan and Farid.", "between", {"a": "Bala", "b": "Elan", "c": "Farid"}),
        ],
    },
    {
        "order": 7,
        "title": "Conference Table",
        "difficulty": "medium",
        "description": "Seven delegates sit along one side of a conference table, facing the stage. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid", "Gowri"],
        "clues": [
            ("Charan does not sit next to Arun.", "not_next_to", {"a": "Charan", "b": "Arun"}),
            ("Arun does not sit next to Elan.", "not_next_to", {"a": "Arun", "b": "Elan"}),
            ("Elan sits immediately to the left of Divya.", "immediately_left_of", {"a": "Elan", "b": "Divya"}),
            ("Charan sits somewhere to the left of Arun.", "left_of", {"a": "Charan", "b": "Arun"}),
            ("Bala sits immediately to the left of Gowri.", "immediately_left_of", {"a": "Bala", "b": "Gowri"}),
            ("Charan does not sit next to Farid.", "not_next_to", {"a": "Charan", "b": "Farid"}),
            ("Divya sits at one of the two ends.", "at_end", {"a": "Divya"}),
        ],
    },
    {
        "order": 8,
        "title": "Wedding Front Row",
        "difficulty": "hard",
        "description": "Seven guests sit in the front row at a wedding, facing the stage. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid", "Gowri"],
        "clues": [
            ("Gowri does not sit at either end.", "not_at_end", {"a": "Gowri"}),
            ("Divya sits between Gowri and Elan.", "between", {"a": "Divya", "b": "Gowri", "c": "Elan"}),
            ("Charan sits immediately to the left of Farid.", "immediately_left_of", {"a": "Charan", "b": "Farid"}),
            ("Bala sits immediately to the left of Arun.", "immediately_left_of", {"a": "Bala", "b": "Arun"}),
            ("Bala does not sit next to Gowri.", "not_next_to", {"a": "Bala", "b": "Gowri"}),
            ("Gowri sits somewhere to the left of Arun.", "left_of", {"a": "Gowri", "b": "Arun"}),
            ("Elan sits somewhere to the left of Charan.", "left_of", {"a": "Elan", "b": "Charan"}),
        ],
    },
    {
        "order": 9,
        "title": "Cinema Night",
        "difficulty": "hard",
        "description": "Eight friends sit in one row at the cinema, facing the screen. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid", "Gowri", "Hari"],
        "clues": [
            ("Hari does not sit next to Elan.", "not_next_to", {"a": "Hari", "b": "Elan"}),
            ("Hari sits somewhere to the left of Charan.", "left_of", {"a": "Hari", "b": "Charan"}),
            ("Arun sits somewhere to the left of Elan.", "left_of", {"a": "Arun", "b": "Elan"}),
            ("Farid sits somewhere to the left of Hari.", "left_of", {"a": "Farid", "b": "Hari"}),
            ("Gowri sits between Arun and Elan.", "between", {"a": "Gowri", "b": "Arun", "c": "Elan"}),
            ("Elan sits next to Farid.", "next_to", {"a": "Elan", "b": "Farid"}),
            ("Divya sits immediately to the left of Charan.", "immediately_left_of", {"a": "Divya", "b": "Charan"}),
            ("Charan does not sit at either end.", "not_at_end", {"a": "Charan"}),
        ],
    },
    {
        "order": 10,
        "title": "The Interview Panel",
        "difficulty": "hard",
        "description": "Eight panelists sit in a row behind a long desk, facing the candidate. Seat 1 is the leftmost seat.",
        "people": ["Arun", "Bala", "Charan", "Divya", "Elan", "Farid", "Gowri", "Hari"],
        "clues": [
            ("Arun sits between Gowri and Charan.", "between", {"a": "Arun", "b": "Gowri", "c": "Charan"}),
            ("Hari sits between Divya and Farid.", "between", {"a": "Hari", "b": "Divya", "c": "Farid"}),
            ("Arun sits next to Divya.", "next_to", {"a": "Arun", "b": "Divya"}),
            ("Bala sits immediately to the left of Charan.", "immediately_left_of", {"a": "Bala", "b": "Charan"}),
            ("Arun sits immediately to the left of Hari.", "immediately_left_of", {"a": "Arun", "b": "Hari"}),
            ("Bala sits next to Farid.", "next_to", {"a": "Bala", "b": "Farid"}),
            ("Charan does not sit at either end.", "not_at_end", {"a": "Charan"}),
        ],
    },
]


class Command(BaseCommand):
    help = "Add the starter seating puzzles (skips any order number that already exists)"

    def handle(self, *args, **options):
        for data in PUZZLES:
            # skip puzzles that were already added
            if Puzzle.objects.filter(order=data["order"]).exists():
                self.stdout.write(f"Skipped puzzle {data['order']} (already exists)")
                continue

            # make sure the clues leave exactly one valid answer
            clue_pairs = [(t, p) for _, t, p in data["clues"]]
            solutions = count_solutions(data["people"], clue_pairs)
            if solutions != 1:
                self.stdout.write(self.style.WARNING(
                    f"Puzzle {data['order']} has {solutions} solutions, expected 1"))

            puzzle = Puzzle.objects.create(
                order=data["order"],
                title=data["title"],
                difficulty=data["difficulty"],
                description=data["description"],
                people=data["people"],
            )
            for text, clue_type, params in data["clues"]:
                Clue.objects.create(puzzle=puzzle, text=text, clue_type=clue_type, params=params)
            self.stdout.write(self.style.SUCCESS(f"Added puzzle {data['order']}: {data['title']}"))
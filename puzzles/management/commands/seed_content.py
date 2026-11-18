from django.core.management.base import BaseCommand

from puzzles.models import Category, Puzzle, Question

CATEGORIES = [
    {"slug": "seating-arrangement", "name": "Seating Arrangement", "kind": "seating", "icon": "🪑", "order": 1,
     "description": "Drag people onto seats so that every clue is satisfied."},
    {"slug": "blood-relations", "name": "Blood Relations", "kind": "mcq", "icon": "👪", "order": 2,
     "description": "Work out how people in a family are related to each other."},
    {"slug": "number-series", "name": "Number Series", "kind": "mcq", "icon": "🔢", "order": 3,
     "description": "Find the pattern and pick the number that comes next."},
    {"slug": "direction-sense", "name": "Direction Sense", "kind": "mcq", "icon": "🧭", "order": 4,
     "description": "Follow the turns and find the final direction or distance."},
]

# Each question: (difficulty, text, options, correct_index, explanation)
QUESTIONS = {
    "blood-relations": [
        ("easy",
         "Pointing to a man, Ravi says, \"He is the son of my father's only son.\" How is the man related to Ravi?",
         ["Brother", "Son", "Nephew", "Cousin"], 1,
         "Ravi's father's only son is Ravi himself, so the man is Ravi's son."),
        ("easy",
         "Anil is Bina's father. Bina is Chitra's mother. Dev is Chitra's brother. How is Anil related to Dev?",
         ["Father", "Uncle", "Grandfather", "Brother"], 2,
         "Bina is the mother of both Chitra and Dev. Anil is Bina's father, so he is Dev's grandfather."),
        ("easy",
         "Ravi's father is the brother of Sunil. Sunil's daughter is Kala. How is Kala related to Ravi?",
         ["Sister", "Niece", "Aunt", "Cousin"], 3,
         "Ravi's father and Sunil are brothers, so their children (Ravi and Kala) are cousins."),
        ("medium",
         "Pointing to a lady, Kavya says, \"She is the daughter of the mother of my husband.\" How is the lady related to Kavya?",
         ["Sister", "Mother-in-law", "Sister-in-law", "Cousin"], 2,
         "The mother of Kavya's husband is her mother-in-law. That woman's daughter is Kavya's husband's sister, which makes her Kavya's sister-in-law."),
        ("medium",
         "A is the father of B. B is the sister of C. C is the son of D. How is D related to A?",
         ["Sister", "Wife", "Daughter", "Mother"], 1,
         "B and C are A's children, and D is C's parent. D is the other parent, so D is A's wife."),
        ("medium",
         "A is B's sister. C is B's mother. D is C's father. E is D's mother. How is A related to E?",
         ["Granddaughter", "Daughter", "Great-granddaughter", "Great-grandmother"], 2,
         "A is C's daughter. D is C's father, so D is A's grandfather. E is D's mother, so E is A's great-grandmother. A is E's great-granddaughter."),
        ("hard",
         "P and Q are brothers. R is Q's mother. S is P's father. T is S's father. U is T's mother. How is R related to U?",
         ["Daughter-in-law", "Granddaughter", "Sister-in-law", "Granddaughter-in-law"], 3,
         "R is S's wife. U is T's mother and T is S's father, so U is S's grandmother. R is the wife of U's grandson, so R is U's granddaughter-in-law."),
    ],
    "number-series": [
        ("easy", "What comes next?\n2, 4, 8, 16, 32, ?", ["48", "64", "62", "128"], 1,
         "Each number is double the previous one: 32 x 2 = 64."),
        ("easy", "What comes next?\n1, 4, 9, 16, 25, ?", ["30", "34", "36", "49"], 2,
         "These are perfect squares: 1, 2, 3, 4, 5 squared. The next is 6 squared = 36."),
        ("medium", "What comes next?\n3, 6, 11, 18, 27, ?", ["36", "38", "40", "45"], 1,
         "The differences are 3, 5, 7, 9, so the next difference is 11: 27 + 11 = 38."),
        ("medium", "What comes next?\n2, 3, 5, 7, 11, 13, ?", ["15", "16", "17", "19"], 2,
         "These are prime numbers in order. The prime after 13 is 17."),
        ("medium", "What comes next?\n2, 6, 12, 20, 30, ?", ["40", "42", "44", "36"], 1,
         "Each term is n x (n + 1): 1x2, 2x3, 3x4, 4x5, 5x6, so the next is 6x7 = 42."),
        ("hard", "What comes next?\n4, 9, 19, 39, 79, ?", ["158", "119", "160", "159"], 3,
         "Each term is the previous one times 2, plus 1: 79 x 2 + 1 = 159."),
        ("hard", "What comes next?\n10, 5, 12, 6, 14, 7, ?", ["8", "16", "15", "18"], 1,
         "Two series are mixed. Odd positions go 10, 12, 14, then 16. Even positions go 5, 6, 7. The next term is in the first series: 16."),
    ],
    "direction-sense": [
        ("easy",
         "Ravi walks 5 km north, then turns right and walks 3 km. In which direction is he from his starting point?",
         ["North-West", "South-East", "North-East", "East"], 2,
         "He is 5 km north and 3 km east of the start, so he is to the north-east."),
        ("easy",
         "A man faces north. He turns 90 degrees right, then 90 degrees right again, then 90 degrees left. Which direction is he facing now?",
         ["East", "West", "South", "North"], 0,
         "North, then right = East, then right = South, then left = East."),
        ("easy",
         "Priya walks 6 km south, then turns west and walks 8 km. How far is she from her starting point?",
         ["8 km", "10 km", "12 km", "14 km"], 1,
         "She forms a right triangle with sides 6 and 8, so the distance is sqrt(36 + 64) = 10 km."),
        ("medium",
         "Kumar walks 10 m east, turns right and walks 15 m, then turns right again and walks 10 m. How far and in which direction is he from his starting point?",
         ["15 m north", "10 m west", "35 m south", "15 m south"], 3,
         "East 10 m, then south 15 m, then west 10 m. The east and west moves cancel, leaving him 15 m south of the start."),
        ("medium",
         "A boy faces east. He turns 90 degrees anticlockwise, then 135 degrees clockwise. Which direction is he facing now?",
         ["South-West", "North-East", "South-East", "North-West"], 2,
         "East, then 90 degrees anticlockwise = North. Turning 135 degrees clockwise from North gives South-East."),
        ("medium",
         "After sunrise, Vikas is standing and facing a pole. The shadow of the pole falls on his right-hand side. Which direction is Vikas facing?",
         ["South", "North", "East", "West"], 0,
         "After sunrise the sun is in the east, so shadows fall towards the west. The shadow is on his right, so his right is west. The direction whose right side is west is south, so he faces south."),
        ("hard",
         "Asha walks 9 km north, turns right and walks 12 km, then turns right again and walks 4 km. How far is she from her starting point?",
         ["11 km", "12 km", "13 km", "15 km"], 2,
         "She ends 12 km east and (9 - 4) = 5 km north of the start. The distance is sqrt(144 + 25) = 13 km."),
    ],
}


class Command(BaseCommand):
    help = "Create the categories, attach existing seating puzzles, and add the multiple-choice questions"

    def handle(self, *args, **options):
        # create (or update) the four categories
        for data in CATEGORIES:
            slug = data["slug"]
            Category.objects.update_or_create(
                slug=slug,
                defaults={k: v for k, v in data.items() if k != "slug"},
            )
        self.stdout.write(self.style.SUCCESS("Categories ready"))

        # attach the seating puzzles we already have to the seating category
        seating = Category.objects.get(slug="seating-arrangement")
        moved = Puzzle.objects.filter(category__isnull=True).update(category=seating)
        self.stdout.write(f"Attached {moved} seating puzzle(s) to {seating.name}")

        # add the multiple-choice questions (running again updates them, no duplicates)
        for slug, items in QUESTIONS.items():
            category = Category.objects.get(slug=slug)
            for number, (difficulty, text, options, correct_index, explanation) in enumerate(items, start=1):
                # basic sanity checks on every question
                assert len(options) == 4 and 0 <= correct_index < 4, f"Bad question {slug} #{number}"
                Question.objects.update_or_create(
                    category=category,
                    order=number,
                    defaults={
                        "difficulty": difficulty,
                        "text": text,
                        "options": options,
                        "correct_index": correct_index,
                        "explanation": explanation,
                    },
                )
            self.stdout.write(self.style.SUCCESS(f"{category.name}: {len(items)} questions"))
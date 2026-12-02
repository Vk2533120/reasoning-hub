# Reasoning Hub 🧠

<img width="1915" height="886" alt="image" src="https://github.com/user-attachments/assets/dd41b698-0774-4750-9334-a553a96fdddd" />


<img width="1908" height="862" alt="image" src="https://github.com/user-attachments/assets/f95b9ed6-f897-4510-a5f5-d6eebf92a019" />



The project I'm most proud of is a reasoning practice platform I built with Django. It started with seating arrangement puzzles.

The problem: Students preparing for competitive exams face reasoning questions like seating arrangement, blood relations, and direction sense. Normally they solve these on paper, drawing diagrams by hand. That's slow, it's easy to make mistakes, and when the answer is wrong they don't know where they went wrong. There's also no easy way to track progress.

My solution: A web app where the student solves the puzzle on screen. For seating arrangement, they drag and drop people into seats, click submit, and the app checks the arrangement against the puzzle's conditions. If it's wrong, they rearrange and try again. So they get instant feedback and don't need pen and paper.

What I built: The first version had 10 seating puzzles with rows-only seating. Then I extended it with four categories (seating, blood relations, number series, direction sense), user accounts, and a dashboard showing progress. In Django, I used models to store puzzles and attempts, validation logic to check answers on the server, and a drag-and-drop frontend.

What's next: I'm planning to make direction sense and blood relations interactive too, with the student drawing the path or building the family tree on screen

A drag-and-drop reasoning puzzle game built with Django. Seat everyone correctly using the clues. Wrong answers highlight the clues that failed, so you can rearrange and try again.

## Features
- 10 seating-arrangement puzzles (easy to hard)
- Drag and drop seating (desktop browsers)
- Answers are checked on the server
- Stars for fewer mistakes
- Admin panel to add more puzzles

## Run it locally (Windows)

```powershell
git clone https://github.com/YOUR-USERNAME/reasoning-hub.git
cd reasoning-hub

python -m venv venv
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt

python manage.py migrate
python manage.py seed_puzzles
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

On Mac/Linux, activate with `source venv/bin/activate` instead.

## Optional: admin panel

```powershell
python manage.py createsuperuser
```

Then open http://127.0.0.1:8000/admin/ to add or edit puzzles.

## Tech
Django, JavaScript (HTML5 drag and drop), SQLite

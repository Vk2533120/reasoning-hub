# Reasoning Hub 🧠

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

# Event Portal

A small Flask event portal with:

- Management and Student login buttons
- Management password: `psvasc`
- Student password: `prince2023`
- Management event creation
- Student calendar view with event details
- JSON-backed event storage in `data/events.json`

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000/login`.

## Render

Use this Start Command:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

## Notes

Events are saved by Flask, so they are shared through the app instead of being stored only in one browser's local storage.

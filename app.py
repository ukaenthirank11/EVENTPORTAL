from __future__ import annotations

import json
import os
import uuid
from datetime import date, datetime
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EVENTS_FILE = DATA_DIR / "events.json"

MANAGEMENT_PASSWORD = "psvasc"
STUDENT_PASSWORD = "prince2023"
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "event-portal-dev-secret")


def ensure_data_file(path: Path, default_data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(json.dumps(default_data, indent=2), encoding="utf-8")


def read_json(path: Path, default_data):
    ensure_data_file(path, default_data)
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path: Path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)


def current_user():
    return session.get("user")


def login_required():
    return current_user() is not None


def staff_required():
    user = current_user()
    return user is not None and user.get("role") == "staff"


def student_required():
    user = current_user()
    return user is not None and user.get("role") == "student"


def build_stats(events):
    today_iso = date.today().isoformat()
    upcoming = [event for event in events if event["date"] >= today_iso]
    today_events = [event for event in events if event["date"] == today_iso]
    return {
        "upcoming": len(upcoming),
        "today": len(today_events),
    }


def normalize_event(event):
    normalized = dict(event)
    normalized.setdefault("id", str(uuid.uuid4()))
    normalized["title"] = str(normalized.get("title") or "Untitled Event").strip() or "Untitled Event"
    normalized["date"] = str(normalized.get("date") or date.today().isoformat()).strip() or date.today().isoformat()
    normalized["time"] = str(normalized.get("time") or "").strip()
    normalized["location"] = str(normalized.get("location") or "").strip()
    normalized["category"] = str(normalized.get("category") or "Event").strip() or "Event"
    normalized["organizer"] = str(normalized.get("organizer") or "Management").strip() or "Management"
    normalized["description"] = str(normalized.get("description") or "").strip()
    normalized["audience"] = str(normalized.get("audience") or "Campus").strip() or "Campus"
    normalized["registrationLink"] = str(normalized.get("registrationLink") or "").strip()
    normalized["createdBy"] = str(normalized.get("createdBy") or "management").strip() or "management"
    return normalized


def get_events():
    events = [normalize_event(event) for event in read_json(EVENTS_FILE, [])]
    return sorted(events, key=lambda item: f"{item['date']}T{item.get('time') or '23:59'}")


def save_event_from_form(form):
    title = form.get("title", "").strip()
    event_date = form.get("date", "").strip()
    if not title or not event_date:
        return False

    event = {
        "id": str(uuid.uuid4()),
        "title": title,
        "date": event_date,
        "time": form.get("time", "").strip(),
        "location": form.get("location", "").strip(),
        "category": form.get("category", "Event").strip() or "Event",
        "organizer": current_user().get("name", "Management") if current_user() else "Management",
        "description": form.get("description", "").strip(),
        "audience": form.get("audience", "Campus").strip() or "Campus",
        "registrationLink": form.get("registration_link", "").strip(),
        "createdBy": current_user().get("name", "management") if current_user() else "management",
    }

    events = read_json(EVENTS_FILE, [])
    events.append(event)
    write_json(EVENTS_FILE, events)
    return True


@app.context_processor
def inject_globals():
    return {"current_user": current_user()}


@app.route("/")
def index():
    if login_required():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        selected_role = request.form.get("role", "student").strip().lower()
        password = request.form.get("password", "")

        if selected_role not in {"staff", "student"}:
            selected_role = "student"

        expected_password = MANAGEMENT_PASSWORD if selected_role == "staff" else STUDENT_PASSWORD
        if password != expected_password:
            flash("Wrong password.", "error")
            return render_template("login.html")

        session["user"] = {
            "name": "Management" if selected_role == "staff" else "Student",
            "role": selected_role,
        }
        if selected_role == "staff":
            return redirect(url_for("staff_user_info"))
        return redirect(url_for("student_calendar"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect(url_for("login"))

    if current_user().get("role") == "staff":
        return redirect(url_for("staff_user_info"))
    return redirect(url_for("student_calendar"))


@app.route("/staff-info", methods=["GET", "POST"])
def staff_user_info():
    if not staff_required():
        flash("Management login required.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form.get("name", "").strip() or "Management"
        user = dict(current_user())
        user["name"] = name
        session["user"] = user
        return redirect(url_for("staff_event_details"))

    return render_template("staff_info.html")


@app.route("/staff-event", methods=["GET", "POST"])
def staff_event_details():
    if not staff_required():
        flash("Management login required.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        if not save_event_from_form(request.form):
            flash("Complete the event name and date.", "error")
            return render_template("staff_event.html")

        session.clear()
        flash("Saved.", "success")
        return redirect(url_for("login"))

    return render_template("staff_event.html")


@app.route("/student-calendar")
def student_calendar():
    if not login_required():
        return redirect(url_for("login"))
    if not student_required():
        return redirect(url_for("staff_user_info"))

    events = get_events()
    stats = build_stats(events)
    return render_template(
        "student_calendar.html",
        dashboard_payload={
            "events": events,
            "stats": stats,
            "today": date.today().isoformat(),
            "monthLabel": datetime.today().strftime("%B %Y"),
        },
    )


@app.route("/events", methods=["POST"])
def create_event():
    if not staff_required():
        flash("Management login required.", "error")
        return redirect(url_for("dashboard"))

    if not save_event_from_form(request.form):
        flash("Complete the event name and date.", "error")
        return redirect(url_for("staff_event_details"))

    flash("Event added.", "success")
    return redirect(url_for("staff_event_details"))


@app.route("/api/events")
def api_events():
    if not login_required():
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify(get_events())


if __name__ == "__main__":
    ensure_data_file(EVENTS_FILE, [])
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)

<div align="center">

Gym Tracker API

**A REST API for tracking gym workouts, built with Django and Django REST Framework.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-A30000)
![Status](https://img.shields.io/badge/status-work_in_progress-orange)

</div>

---

## ✨ Planned features

- Token-based authentication (register and login)
- Workouts with exercises, sets, reps and weight
- Per-user data access with custom permissions
- Filtering and pagination
- Workout statistics (weekly volume, personal records)
- OpenAPI documentation

## 🛠️ Tech stack

| Part | Technology |
|------|------------|
| Language | Python 3 |
| Framework | Django |
| API | Django REST Framework |
| Database | SQLite (development) |

## 🚀 Getting started

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/gym-tracker-api.git
cd gym-tracker-api

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Apply migrations and start the server
python manage.py migrate
python manage.py runserver
```

The server will be available at `http://127.0.0.1:8000/`.

## 📌 Status

This project is a work in progress and is being built step by step.
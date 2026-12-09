<div align="center">

Gym Tracker API

**A REST API for tracking gym workouts, built with Django and Django REST Framework.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-A30000)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)

</div>

---

## Features

- Token authentication with user registration and login
- Password strength validation on registration
- Workouts with exercises and individual sets (reps and weight)
- Create a whole workout, with its exercises and sets, in a single request
- Per-user data isolation: every user sees only their own workouts
- Shared exercise catalog, writable by admins only
- Pagination, filtering, search and ordering
- Statistics: total volume, personal records and weekly volume
- Interactive OpenAPI documentation (Swagger UI)
- Automated test suite

## Tech stack

| Part | Technology |
|------|------------|
| Language | Python 3 |
| Framework | Django, Django REST Framework |
| Auth | DRF token authentication |
| Filtering | django-filter |
| Docs | drf-spectacular (OpenAPI 3) |
| Database | SQLite (development) |

## Data model

```
User ──< Workout ──< WorkoutExercise >── Exercise
                           │
                           └──< ExerciseSet (set number, reps, weight)
```

- `Exercise` is a shared catalog entry (for example "Bench Press").
- `Workout` belongs to a user and has a date and notes.
- `WorkoutExercise` links an exercise to a workout.
- `ExerciseSet` is one set of that exercise, with reps and weight in kg.

## Getting started

```bash
# Clone the repository
git clone https://github.com/Mr-igi/gym-tracker-api.git
cd gym-tracker-api

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create your environment file, then set your own SECRET_KEY in .env
cp .env.example .env

# Apply migrations and create an admin user
python manage.py migrate
python manage.py createsuperuser

# Start the development server
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/`.

To generate a new secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## API documentation

Interactive Swagger UI is available at `http://127.0.0.1:8000/api/docs/`.
The raw OpenAPI schema is served at `/api/schema/`.

![Swagger UI](docs/swagger.png)

## Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register/` | Create a new user | No |
| POST | `/api/auth/login/` | Get an auth token | No |
| GET | `/api/exercises/` | List exercises | Yes |
| POST, PUT, PATCH, DELETE | `/api/exercises/` and `/api/exercises/{id}/` | Manage the catalog | Admin only |
| GET, POST | `/api/workouts/` | List or create your workouts | Yes |
| GET, PATCH, DELETE | `/api/workouts/{id}/` | Retrieve, update or delete one of your workouts | Yes |
| GET | `/api/stats/` | Your training statistics | Yes |

Authenticated requests need the header `Authorization: Token <your-token>`.

### Query parameters

| Endpoint | Parameters |
|----------|------------|
| `/api/exercises/` | `muscle_group`, `search`, `page` |
| `/api/workouts/` | `date__gte`, `date__lte`, `search`, `ordering` (`date` or `-date`), `page` |

List responses are paginated (10 per page) and have the shape
`{"count": ..., "next": ..., "previous": ..., "results": [...]}`.

## Example requests

Register and log in:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -d 'username=alice' -d 'email=alice@example.com' -d 'password=Kx9mPq2wLz7'

curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -d 'username=alice' -d 'password=Kx9mPq2wLz7'
```

Create a workout with exercises and sets in one request:

```bash
curl -X POST http://127.0.0.1:8000/api/workouts/ \
  -H "Authorization: Token <your-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2026-12-03",
    "description": "Push day",
    "entries": [
      {
        "exercise": 1,
        "sets": [
          {"set_number": 1, "reps": 10, "weight": "60.00"},
          {"set_number": 2, "reps": 8, "weight": "62.50"}
        ]
      }
    ]
  }'
```

Get your statistics:

```bash
curl -H "Authorization: Token <your-token>" http://127.0.0.1:8000/api/stats/
```

Example response:

```json
{
  "total_workouts": 2,
  "total_volume": "1920.00",
  "personal_records": [{"name": "Bench Press", "max_weight": "65.00"}],
  "weekly_volume": [
    {"week": "2026-11-23", "volume": "940.00"},
    {"week": "2026-11-30", "volume": "980.00"}
  ]
}
```

## Running the tests

```bash
python manage.py test
```

The test suite covers registration and login, authentication requirements,
per-user data isolation, creating nested workouts, catalog permissions,
statistics and the public documentation endpoint.

## Design notes

- The workout owner is always taken from the authenticated user, never from the request body.
- Another user's workout returns `404`, so its existence is not revealed.
- Creating a workout with nested data runs in a database transaction: either everything is saved or nothing is.
- Secrets are read from environment variables (`.env`), which is excluded from version control.

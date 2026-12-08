from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Exercise, ExerciseSet, Workout, WorkoutExercise

User = get_user_model()


class BaseAPITestCase(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pass12345")
        self.bob = User.objects.create_user("bob", password="pass12345")
        self.admin = User.objects.create_user(
            "admin", password="pass12345", is_staff=True
        )
        self.bench = Exercise.objects.create(name="Bench Press", muscle_group="chest")


class AuthTests(APITestCase):
    def test_register_hashes_password_and_hides_it(self):
        response = self.client.post(
            "/api/auth/register/",
            {"username": "newuser", "email": "n@example.com", "password": "StrongPass123"},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        user = User.objects.get(username="newuser")
        self.assertNotEqual(user.password, "StrongPass123")
        self.assertTrue(user.check_password("StrongPass123"))

    def test_login_returns_token(self):
        User.objects.create_user("alice", password="pass12345")
        response = self.client.post(
            "/api/auth/login/", {"username": "alice", "password": "pass12345"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_workouts_require_authentication(self):
        response = self.client.get("/api/workouts/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_register_rejects_weak_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {"username": "weakuser", "email": "w@example.com", "password": "123"},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(username="weakuser").exists())


class WorkoutTests(BaseAPITestCase):
    def test_user_sees_only_own_workouts(self):
        Workout.objects.create(user=self.alice, date="2026-12-01")
        Workout.objects.create(user=self.bob, date="2026-12-02")
        self.client.force_authenticate(user=self.alice)

        response = self.client.get("/api/workouts/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_other_users_workout_returns_404(self):
        workout = Workout.objects.create(user=self.bob, date="2026-12-01")
        self.client.force_authenticate(user=self.alice)

        response = self.client.get(f"/api/workouts/{workout.id}/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_workout_with_entries_and_sets(self):
        self.client.force_authenticate(user=self.alice)
        payload = {
            "date": "2026-12-03",
            "description": "Push day",
            "user": self.bob.id,
            "entries": [
                {
                    "exercise": self.bench.id,
                    "sets": [
                        {"set_number": 1, "reps": 10, "weight": "60.00"},
                        {"set_number": 2, "reps": 8, "weight": "62.50"},
                    ],
                }
            ],
        }

        response = self.client.post("/api/workouts/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Workout.objects.count(), 1)
        self.assertEqual(WorkoutExercise.objects.count(), 1)
        self.assertEqual(ExerciseSet.objects.count(), 2)
        self.assertEqual(Workout.objects.get().user, self.alice)


class ExerciseCatalogTests(BaseAPITestCase):
    def test_catalog_permissions(self):
        payload = {"name": "Squat", "muscle_group": "legs"}

        self.client.force_authenticate(user=self.alice)
        self.assertEqual(
            self.client.get("/api/exercises/").status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            self.client.post("/api/exercises/", payload).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.admin)
        self.assertEqual(
            self.client.post("/api/exercises/", payload).status_code,
            status.HTTP_201_CREATED,
        )


class StatsTests(BaseAPITestCase):
    def test_stats_totals_and_personal_records(self):
        workout = Workout.objects.create(user=self.alice, date="2026-12-01")
        entry = WorkoutExercise.objects.create(workout=workout, exercise=self.bench)
        ExerciseSet.objects.create(
            workout_exercise=entry, set_number=1, reps=10, weight=Decimal("50.00")
        )
        ExerciseSet.objects.create(
            workout_exercise=entry, set_number=2, reps=8, weight=Decimal("55.00")
        )
from django.db import models
from datetime import date
from django.conf import settings

class Exercise(models.Model):
    MUSCLE_GROUP_CHOICES = [
        ("chest", "Chest"),
        ("back", "Back"),
        ("legs", "Legs"),
        ("shoulders", "Shoulders"),
        ("arms", "Arms"),
        ("core", "Core"),
    ]

    name = models.CharField(max_length=100, unique=True)
    muscle_group = models.CharField(max_length=20, choices=MUSCLE_GROUP_CHOICES)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Workout(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="workouts", on_delete=models.CASCADE)
    date = models.DateField(default=date.today)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user} - {self.date}"
    
class WorkoutExercise(models.Model):
    workout = models.ForeignKey(Workout, related_name="entries", on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT)

    def __str__(self):
        return f"{self.workout} - {self.exercise}"
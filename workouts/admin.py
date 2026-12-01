from django.contrib import admin

from .models import Exercise, Workout, WorkoutExercise, ExerciseSet

# Register your models here.

admin.site.register(Exercise)
admin.site.register(Workout)
admin.site.register(WorkoutExercise)
admin.site.register(ExerciseSet)

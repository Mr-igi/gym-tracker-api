from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Exercise, ExerciseSet, Workout, WorkoutExercise

User = get_user_model()


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ["id", "name", "muscle_group", "description"]


class ExerciseSetSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExerciseSet
        fields = ["id", "set_number", "reps", "weight"]


class WorkoutExerciseSerializer(serializers.ModelSerializer):
    exercise_name = serializers.CharField(source="exercise.name", read_only=True)
    sets = ExerciseSetSerializer(many=True, read_only=True)

    class Meta:
        model = WorkoutExercise
        fields = ["id", "exercise", "exercise_name", "sets"]


class WorkoutSerializer(serializers.ModelSerializer):
    entries = WorkoutExerciseSerializer(many=True, read_only=True)

    class Meta:
        model = Workout
        fields = ["id", "user", "date", "description", "entries"]
        read_only_fields = ["user"]


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
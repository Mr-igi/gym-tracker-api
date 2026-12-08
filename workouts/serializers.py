from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError as DjangoValidationError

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
    sets = ExerciseSetSerializer(many=True)

    class Meta:
        model = WorkoutExercise
        fields = ["id", "exercise", "exercise_name", "sets"]


class WorkoutSerializer(serializers.ModelSerializer):
    entries = WorkoutExerciseSerializer(many=True, required=False)

    class Meta:
        model = Workout
        fields = ["id", "user", "date", "description", "entries"]
        read_only_fields = ["user"]

    @transaction.atomic
    def create(self, validated_data):
        entries_data = validated_data.pop("entries", [])
        workout = Workout.objects.create(**validated_data)

        for entry_data in entries_data:
            sets_data = entry_data.pop("sets", [])
            entry = WorkoutExercise.objects.create(workout=workout, **entry_data)

            for set_data in sets_data:
                ExerciseSet.objects.create(workout_exercise=entry, **set_data)

        return workout

    def update(self, instance, validated_data):
        if "entries" in validated_data:
            raise serializers.ValidationError(
                {"entries": "Updating entries is not supported yet."}
            )
        return super().update(instance, validated_data)


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate_password(self, value):
        try:
            password_validation.validate_password(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(list(error.messages))
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
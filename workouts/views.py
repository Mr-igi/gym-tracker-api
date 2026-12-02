from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny

from .models import Exercise, Workout
from .serializers import (
    ExerciseSerializer,
    RegisterSerializer,
    WorkoutSerializer,
)

class ExerciseViewSet(viewsets.ModelViewSet):
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer


class WorkoutViewSet(viewsets.ModelViewSet):
    queryset = Workout.objects.all()
    serializer_class = WorkoutSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
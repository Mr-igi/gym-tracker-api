from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny

from .models import Exercise, Workout
from .permissions import IsAdminOrReadOnly
from .serializers import (
    ExerciseSerializer,
    RegisterSerializer,
    WorkoutSerializer,
)


class ExerciseViewSet(viewsets.ModelViewSet):
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["muscle_group"]
    search_fields = ["name"]
    ordering = ["name"]


class WorkoutViewSet(viewsets.ModelViewSet):
    serializer_class = WorkoutSerializer
    filterset_fields = {"date": ["gte", "lte"]}
    search_fields = ["description"]
    ordering_fields = ["date"]
    ordering = ["-date"]

    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).prefetch_related(
            "entries__exercise", "entries__sets"
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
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


class WorkoutViewSet(viewsets.ModelViewSet):
    serializer_class = WorkoutSerializer

    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).prefetch_related(
            "entries__exercise", "entries__sets"
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
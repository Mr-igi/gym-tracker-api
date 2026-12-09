from django.db.models import DecimalField, ExpressionWrapper, F, Max, Sum
from django.db.models.functions import TruncWeek
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from .models import Exercise, ExerciseSet, Workout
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

@extend_schema(responses=OpenApiTypes.OBJECT)
class StatsView(APIView):
    def get(self, request):
        user_sets = ExerciseSet.objects.filter(
            workout_exercise__workout__user=request.user
        )

        volume = ExpressionWrapper(
            F("reps") * F("weight"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )

        total_workouts = Workout.objects.filter(user=request.user).count()
        total_volume = user_sets.aggregate(total=Sum(volume))["total"] or 0

        personal_records = (
            user_sets.values(name=F("workout_exercise__exercise__name"))
            .annotate(max_weight=Max("weight"))
            .order_by("name")
        )

        weekly_volume = (
            user_sets.annotate(week=TruncWeek("workout_exercise__workout__date"))
            .values("week")
            .annotate(volume=Sum(volume))
            .order_by("week")
        )

        return Response(
            {
                "total_workouts": total_workouts,
                "total_volume": total_volume,
                "personal_records": personal_records,
                "weekly_volume": weekly_volume,
            }
        )
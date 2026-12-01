from rest_framework.routers import DefaultRouter

from .views import ExerciseViewSet

router = DefaultRouter()
router.register("exercises", ExerciseViewSet)

urlpatterns = router.urls
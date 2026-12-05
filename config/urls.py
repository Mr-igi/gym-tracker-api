from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from workouts.views import RegisterView, StatsView
from workouts.views import RegisterView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", obtain_auth_token),
    path("api/auth/register/", RegisterView.as_view()),
    path("api/", include("workouts.urls")),
    path("api/stats/", StatsView.as_view()),
]
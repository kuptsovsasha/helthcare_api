from django.urls import path

from homecare_app.visits.views import (
    CaregiverStatsView,
    VisitDetailView,
    VisitListCreateView,
)

app_name = "visits"

urlpatterns = [
    path("", VisitListCreateView.as_view(), name="visit-list"),
    path("<int:pk>/", VisitDetailView.as_view(), name="visit-detail"),
    path(
        "caregivers/<int:caregiver_id>/stats/",
        CaregiverStatsView.as_view(),
        name="caregiver-stats",
    ),
]

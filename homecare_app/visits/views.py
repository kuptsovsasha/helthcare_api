from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response
from rest_framework.views import APIView

from homecare_app.visits.filters import VisitFilter
from homecare_app.visits.models import Visit
from homecare_app.visits.serializers import (
    CaregiverStatsSerializer,
    VisitCreateSerializer,
    VisitDetailSerializer,
    VisitListSerializer,
    VisitUpdateSerializer,
)
from homecare_app.visits.services import VisitService


class VisitListCreateView(generics.ListCreateAPIView):
    queryset = Visit.objects.select_related("caregiver", "patient")
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = VisitFilter
    ordering_fields = ["start_date_time", "end_date_time", "status", "number"]
    ordering = ["-start_date_time"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return VisitCreateSerializer
        return VisitListSerializer


class VisitDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Visit.objects.select_related("caregiver", "patient").prefetch_related(
        "duty_results__duty"
    )

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return VisitUpdateSerializer
        return VisitDetailSerializer

    def destroy(self, request, *args, **kwargs):
        visit = self.get_object()
        VisitService.delete_visit(visit)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CaregiverStatsView(APIView):

    def get(self, request, caregiver_id):
        stats = VisitService.get_caregiver_stats(caregiver_id)
        serializer = CaregiverStatsSerializer(stats)
        return Response(serializer.data)

from django_filters import rest_framework as filters

from homecare_app.visits.models import Visit, VisitStatus


class VisitFilter(filters.FilterSet):
    status = filters.ChoiceFilter(choices=VisitStatus.choices)
    caregiver = filters.NumberFilter(field_name="caregiver_id")
    patient = filters.NumberFilter(field_name="patient_id")
    start_date_from = filters.DateTimeFilter(
        field_name="start_date_time",
        lookup_expr="gte",
    )
    start_date_to = filters.DateTimeFilter(
        field_name="start_date_time",
        lookup_expr="lte",
    )

    class Meta:
        model = Visit
        fields = ["status", "caregiver", "patient"]

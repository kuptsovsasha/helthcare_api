from homecare_app.visits.models import DutyResult, DutyResultStatus, Visit, VisitStatus


class VisitService:
    @staticmethod
    def delete_visit(visit: Visit) -> None:
        """
        Delete a visit.
        - Not completed visits: hard delete
        - Completed visits: soft delete
        """
        if visit.status != VisitStatus.COMPLETED:
            visit.delete()
        else:
            visit.soft_delete()

    @staticmethod
    def get_caregiver_stats(caregiver_id: int) -> dict:
        """Get unfinished visits and duties count for a caregiver."""
        unfinished_statuses = [
            VisitStatus.SCHEDULED,
            VisitStatus.IN_PROGRESS,
        ]

        unfinished_visits = Visit.objects.filter(
            caregiver_id=caregiver_id,
            status__in=unfinished_statuses,
        ).count()

        unfinished_duties = DutyResult.objects.filter(
            visit__caregiver_id=caregiver_id,
            visit__status__in=unfinished_statuses,
            status=DutyResultStatus.NOT_DONE,
        ).count()

        return {
            "unfinished_visits": unfinished_visits,
            "unfinished_duties": unfinished_duties,
        }

    @staticmethod
    def mark_missed_visits() -> int:
        """Mark scheduled visits that have passed their end_date_time as missed."""
        from django.utils import timezone

        updated = Visit.objects.filter(
            status=VisitStatus.SCHEDULED,
            end_date_time__lt=timezone.now(),
        ).update(status=VisitStatus.MISSED)

        return updated

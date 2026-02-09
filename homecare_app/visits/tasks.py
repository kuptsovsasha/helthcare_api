from celery import shared_task

from homecare_app.visits.services import VisitService


@shared_task
def mark_missed_visits():
    """Mark scheduled visits that have passed their end time as missed."""
    count = VisitService.mark_missed_visits()
    return f"Marked {count} visits as missed"

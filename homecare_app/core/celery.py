import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "homecare_app.core.settings")

app = Celery("homecare_app")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# Schedule for marking missed visits
app.conf.beat_schedule = {
    "mark-missed-visits": {
        "task": "homecare_app.visits.tasks.mark_missed_visits",
        "schedule": 300.0,  # every 5 minutes
    },
}

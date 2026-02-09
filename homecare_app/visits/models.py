from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from homecare_app.core.common import SoftDeleteMixin, TimestampMixin


class Duty(TimestampMixin):
    """Task or responsibility to be completed during a visit."""

    name = models.CharField(max_length=255)
    duration = models.DurationField(help_text="Duration in format HH:MM:SS")

    class Meta:
        verbose_name = "duty"
        verbose_name_plural = "duties"
        ordering = ["name"]

    def __str__(self):
        return self.name


class VisitStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Scheduled"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"
    CANCELED = "canceled", "Canceled"
    MISSED = "missed", "Missed"


class Visit(TimestampMixin, SoftDeleteMixin):
    """Scheduled period during which a caregiver provides services to a patient."""

    MAX_DUTIES = 5

    number = models.CharField(max_length=4, unique=True, editable=False)
    caregiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="caregiver_visits",
        limit_choices_to={"user_type": "caregiver"},
    )
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="patient_visits",
        limit_choices_to={"user_type": "patient"},
    )
    start_date_time = models.DateTimeField()
    end_date_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=VisitStatus.choices,
        default=VisitStatus.SCHEDULED,
    )
    duties = models.ManyToManyField(Duty, through="DutyResult", related_name="visits")
    description = models.TextField(max_length=500, blank=True)

    class Meta:
        verbose_name = "visit"
        verbose_name_plural = "visits"
        ordering = ["-start_date_time"]

    def __str__(self):
        return f"Visit {self.number}"

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self._generate_number()
        super().save(*args, **kwargs)

    def _generate_number(self):
        last_visit = Visit.all_objects.order_by("-id").first()
        if last_visit and last_visit.number:
            last_num = int(last_visit.number)
            return str(last_num + 1).zfill(4)
        return "0001"

    def clean(self):
        if self.start_date_time and self.end_date_time:
            if self.start_date_time >= self.end_date_time:
                raise ValidationError("End date must be after start date.")


class DutyResultStatus(models.TextChoices):
    DONE = "done", "Done"
    NOT_DONE = "not_done", "Not Done"


class DutyResult(TimestampMixin):
    """Completion status of a specific duty performed during a visit."""

    visit = models.ForeignKey(
        Visit, on_delete=models.CASCADE, related_name="duty_results"
    )
    duty = models.ForeignKey(
        Duty, on_delete=models.PROTECT, related_name="duty_results"
    )
    status = models.CharField(
        max_length=20,
        choices=DutyResultStatus.choices,
        default=DutyResultStatus.NOT_DONE,
    )

    class Meta:
        verbose_name = "duty result"
        verbose_name_plural = "duty results"
        unique_together = ["visit", "duty"]

    def __str__(self):
        return f"{self.duty.name} - {self.status}"

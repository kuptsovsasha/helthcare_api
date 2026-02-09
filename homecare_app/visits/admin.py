from django.contrib import admin

from homecare_app.visits.models import Duty, DutyResult, Visit


@admin.register(Duty)
class DutyAdmin(admin.ModelAdmin):
    list_display = ["name", "duration", "created_at"]
    search_fields = ["name"]
    ordering = ["name"]


class DutyResultInline(admin.TabularInline):
    model = DutyResult
    extra = 1
    max_num = Visit.MAX_DUTIES


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = [
        "number",
        "caregiver",
        "patient",
        "start_date_time",
        "end_date_time",
        "status",
    ]
    list_filter = ["status", "is_deleted"]
    search_fields = ["number", "caregiver__email", "patient__email"]
    readonly_fields = ["number", "created_at", "updated_at"]
    ordering = ["-start_date_time"]
    inlines = [DutyResultInline]

    def get_queryset(self, request):
        return Visit.all_objects.all()


@admin.register(DutyResult)
class DutyResultAdmin(admin.ModelAdmin):
    list_display = ["visit", "duty", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["visit__number", "duty__name"]

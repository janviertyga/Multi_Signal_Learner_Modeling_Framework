from django.contrib import admin

from .models import AssessmentResult, InteractionLog


@admin.register(InteractionLog)
class InteractionLogAdmin(admin.ModelAdmin):
    list_display = ("student", "event_type", "timestamp", "response_correct", "mastery_at_event", "synced_from_offline")
    list_filter = ("event_type", "synced_from_offline")
    search_fields = ("student__username",)


@admin.register(AssessmentResult)
class AssessmentResultAdmin(admin.ModelAdmin):
    list_display = ("student", "assessment", "score_percent", "started_at", "completed_at")
    list_filter = ("assessment",)

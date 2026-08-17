"""
interaction models — the "interaction log store" and "assessment results
store" in the data layer (Section 3.5.1, Layer 4), and the concrete
implementation of the Platform Interaction Log instrument (Section 3.8.3a).
"""
from django.conf import settings
from django.db import models


class InteractionLog(models.Model):
    """
    One event in the fixed taxonomy defined in Section 3.8.3(a): login,
    item_attempt, item_response, hint_request, recommendation_view,
    content_access, logout, sync_event.
    """

    class EventType(models.TextChoices):
        LOGIN = "login", "Login"
        ITEM_ATTEMPT = "item_attempt", "Item attempt"
        ITEM_RESPONSE = "item_response", "Item response"
        HINT_REQUEST = "hint_request", "Hint request"
        RECOMMENDATION_VIEW = "recommendation_view", "Recommendation view"
        CONTENT_ACCESS = "content_access", "Content access"
        LOGOUT = "logout", "Logout"
        SYNC_EVENT = "sync_event", "Sync event"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interaction_logs"
    )
    event_type = models.CharField(max_length=25, choices=EventType.choices)
    timestamp = models.DateTimeField()
    skill = models.ForeignKey(
        "content.Skill", on_delete=models.SET_NULL, null=True, blank=True, related_name="interaction_logs"
    )
    question = models.ForeignKey(
        "content.Question", on_delete=models.SET_NULL, null=True, blank=True, related_name="interaction_logs"
    )
    module = models.ForeignKey(
        "content.Module", on_delete=models.SET_NULL, null=True, blank=True, related_name="interaction_logs"
    )
    response_correct = models.BooleanField(null=True, blank=True)
    response_latency_ms = models.PositiveIntegerField(null=True, blank=True)
    mastery_at_event = models.FloatField(
        null=True, blank=True,
        help_text="Learner's system-estimated mastery probability at the time of this event (Section 3.5.6).",
    )
    payload = models.JSONField(default=dict, blank=True, help_text="Raw event payload from the client.")
    synced_from_offline = models.BooleanField(
        default=False, help_text="True if this event arrived via the delta-sync endpoint (Section 3.5.7)."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["student", "timestamp"]),
            models.Index(fields=["event_type"]),
        ]

    def __str__(self):
        return f"{self.student} · {self.event_type} @ {self.timestamp:%Y-%m-%d %H:%M}"


class AssessmentResult(models.Model):
    """A completed attempt at one form of the achievement test battery (Section 3.8.3b)."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assessment_results"
    )
    assessment = models.ForeignKey(
        "content.Assessment", on_delete=models.CASCADE, related_name="results"
    )
    raw_responses = models.JSONField(
        default=dict, help_text="Mapping of question_id -> submitted answer."
    )
    score_percent = models.FloatField(null=True, blank=True)
    per_skill_scores = models.JSONField(
        default=dict, blank=True, help_text="Mapping of skill_code -> percent correct for this attempt."
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.student} · {self.assessment} · {self.score_percent}%"

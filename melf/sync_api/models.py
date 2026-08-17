from django.conf import settings
from django.db import models


class SyncedEvent(models.Model):
    """
    Idempotency ledger for the offline delta-sync endpoint (Section 3.5.7):
    ensures an event queued on a student's device and re-sent after a
    dropped connection is only ever applied to the learner model once.
    """

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="synced_events")
    client_event_id = models.CharField(max_length=64)
    device_id = models.CharField(max_length=64)
    interaction_log = models.ForeignKey(
        "interaction.InteractionLog", on_delete=models.SET_NULL, null=True, blank=True
    )
    processed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("student", "client_event_id")]

    def __str__(self):
        return f"{self.student} · {self.client_event_id}"

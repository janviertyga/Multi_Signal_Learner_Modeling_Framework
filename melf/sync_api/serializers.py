from rest_framework import serializers


class OfflineEventSerializer(serializers.Serializer):
    """One queued event from the offline-first client's local SQLite store (Section 3.6.2)."""

    client_event_id = serializers.CharField(
        max_length=64, help_text="Client-generated UUID; used server-side to de-duplicate re-sent events."
    )
    event_type = serializers.CharField()
    question_id = serializers.IntegerField(required=False, allow_null=True)
    submitted_answer = serializers.CharField(required=False, allow_blank=True)
    module_id = serializers.IntegerField(required=False, allow_null=True)
    response_latency_ms = serializers.IntegerField(required=False, allow_null=True)
    timestamp = serializers.DateTimeField()
    payload = serializers.JSONField(required=False, default=dict)


class DeltaSyncRequestSerializer(serializers.Serializer):
    device_id = serializers.CharField(max_length=64)
    events = OfflineEventSerializer(many=True)

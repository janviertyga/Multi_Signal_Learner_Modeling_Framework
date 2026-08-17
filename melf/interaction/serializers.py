from rest_framework import serializers

from .models import AssessmentResult, InteractionLog


class InteractionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = InteractionLog
        fields = [
            "id", "student", "event_type", "timestamp", "skill", "question", "module",
            "response_correct", "response_latency_ms", "mastery_at_event", "payload",
            "synced_from_offline",
        ]
        read_only_fields = ["student", "mastery_at_event"]


class ItemResponseInputSerializer(serializers.Serializer):
    """
    Input for the core 'signal ingestion' event: a student's response to an
    assessment item (Section 3.5.5, step 1 of the adaptive-recommendation cycle).
    """

    question_id = serializers.IntegerField()
    submitted_answer = serializers.CharField(allow_blank=True)
    response_latency_ms = serializers.IntegerField(required=False, min_value=0)
    timestamp = serializers.DateTimeField(required=False)


class AssessmentResultSerializer(serializers.ModelSerializer):
    assessment_title = serializers.CharField(source="assessment.title", read_only=True)

    class Meta:
        model = AssessmentResult
        fields = [
            "id", "student", "assessment", "assessment_title", "raw_responses", "score_percent",
            "per_skill_scores", "started_at", "completed_at",
        ]
        read_only_fields = ["student", "score_percent", "per_skill_scores", "started_at"]

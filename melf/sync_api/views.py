"""
Delta-sync endpoint (Section 3.5.7): "a delta-sync client for intermittent
connectivity" pushes queued offline events here in one batch when
connectivity is restored; the "bandwidth-aware compression and
offline-sync layer" (Figure 3.7) is represented here by accepting one
compact batched payload instead of one request per event.
"""
from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from content.models import Question
from interaction.models import InteractionLog
from learning.services import LearnerModelingService
from learning.tasks_recommend import regenerate_recommendations

from .models import SyncedEvent
from .serializers import DeltaSyncRequestSerializer


class DeltaSyncView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = DeltaSyncRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        device_id = serializer.validated_data["device_id"]
        events = serializer.validated_data["events"]

        modeling_service = LearnerModelingService()
        applied, skipped_duplicates = [], []

        with transaction.atomic():
            for event in events:
                client_event_id = event["client_event_id"]
                if SyncedEvent.objects.filter(student=request.user, client_event_id=client_event_id).exists():
                    skipped_duplicates.append(client_event_id)
                    continue

                log_kwargs = dict(
                    student=request.user,
                    event_type=event["event_type"],
                    timestamp=event["timestamp"],
                    response_latency_ms=event.get("response_latency_ms"),
                    payload=event.get("payload") or {},
                    synced_from_offline=True,
                )

                if event["event_type"] == InteractionLog.EventType.ITEM_RESPONSE and event.get("question_id"):
                    question = Question.objects.select_related("skill", "assessment__module").get(
                        pk=event["question_id"]
                    )
                    correct = question.is_correct(event.get("submitted_answer", ""))
                    profile = modeling_service.record_response(request.user, question, correct)
                    log_kwargs.update(
                        skill=question.skill,
                        question=question,
                        module=question.assessment.module,
                        response_correct=correct,
                        mastery_at_event=profile.skill_mastery.get(question.skill.code),
                    )

                log = InteractionLog.objects.create(**log_kwargs)
                SyncedEvent.objects.create(
                    student=request.user, client_event_id=client_event_id, device_id=device_id, interaction_log=log
                )
                applied.append(client_event_id)

        if applied:
            regenerate_recommendations.delay(request.user.id)

        return Response(
            {
                "server_time": timezone.now().isoformat(),
                "applied": applied,
                "skipped_duplicates": skipped_duplicates,
            },
            status=status.HTTP_200_OK,
        )

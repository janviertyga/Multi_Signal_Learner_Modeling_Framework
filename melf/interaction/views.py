"""
The signal ingestion service (Section 3.5.1, Layer 3 / Figure 3.7): the
API surface that "normalizes accuracy, response-time, and engagement
signals before passing them to the learner modeling engine" (Section 3.5.5).
"""
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from content.models import Question
from learning.services import LearnerModelingService
from learning.tasks_recommend import regenerate_recommendations
from melf_core.permissions import IsStudentSelfOrStaff

from .models import AssessmentResult, InteractionLog
from .serializers import AssessmentResultSerializer, InteractionLogSerializer, ItemResponseInputSerializer


class InteractionLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InteractionLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = InteractionLog.objects.select_related("student", "skill", "question", "module")
        if user.role == "student":
            return qs.filter(student=user)
        if user.role == "teacher":
            return qs.filter(student__school=user.school)
        return qs

    @action(detail=False, methods=["post"], url_path="respond")
    def respond(self, request):
        """
        POST /api/interactions/logs/respond/
        Core event: a student submits an answer to a question. This
        triggers the full Section 3.5.5 cycle: log -> BKT update ->
        (async) recommendation regeneration.
        """
        serializer = ItemResponseInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        question = Question.objects.select_related("skill", "assessment__module").get(pk=data["question_id"])
        correct = question.is_correct(data["submitted_answer"])
        timestamp = data.get("timestamp") or timezone.now()

        modeling_service = LearnerModelingService()
        profile = modeling_service.record_response(request.user, question, correct)

        log = InteractionLog.objects.create(
            student=request.user,
            event_type=InteractionLog.EventType.ITEM_RESPONSE,
            timestamp=timestamp,
            skill=question.skill,
            question=question,
            module=question.assessment.module,
            response_correct=correct,
            response_latency_ms=data.get("response_latency_ms"),
            mastery_at_event=profile.skill_mastery.get(question.skill.code),
            payload={"submitted_answer": data["submitted_answer"]},
        )

        regenerate_recommendations.delay(request.user.id)

        return Response(
            {
                "log_id": log.id,
                "correct": correct,
                "skill": question.skill.code,
                "updated_mastery": profile.skill_mastery.get(question.skill.code),
                "is_at_risk": profile.is_at_risk,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"], url_path="event")
    def event(self, request):
        """Generic event logging for non-response events (login, content_access, recommendation_view, ...)."""
        payload = request.data.copy()
        payload["student"] = request.user.id
        serializer = InteractionLogSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        serializer.save(student=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AssessmentResultViewSet(viewsets.ModelViewSet):
    serializer_class = AssessmentResultSerializer
    permission_classes = [permissions.IsAuthenticated, IsStudentSelfOrStaff]

    def get_queryset(self):
        user = self.request.user
        qs = AssessmentResult.objects.select_related("student", "assessment")
        if user.role == "student":
            return qs.filter(student=user)
        if user.role == "teacher":
            return qs.filter(student__school=user.school)
        return qs

    def perform_create(self, serializer):
        result = serializer.save(student=self.request.user, completed_at=timezone.now())
        self._score(result)

    def _score(self, result: AssessmentResult):
        """
        Score raw_responses against the answer key, roll up per-skill
        percentages (Section 3.8.4), AND feed every response through the
        same BKT learner-modeling pipeline as the single-item quick-check
        endpoint (`/respond/`) — a diagnostic/pre-test battery should
        update the learner's knowledge-state estimate exactly like any
        other signal (Section 3.5.5), not just produce a static score.
        """
        questions = {str(q.id): q for q in result.assessment.questions.select_related("skill")}
        skill_totals: dict[str, list[int]] = {}
        correct_count = 0
        modeling_service = LearnerModelingService()

        for qid, answer in result.raw_responses.items():
            question = questions.get(str(qid))
            if not question:
                continue
            is_correct = question.is_correct(answer)
            correct_count += int(is_correct)
            bucket = skill_totals.setdefault(question.skill.code, [0, 0])
            bucket[0] += int(is_correct)
            bucket[1] += 1

            profile = modeling_service.record_response(result.student, question, is_correct)
            InteractionLog.objects.create(
                student=result.student,
                event_type=InteractionLog.EventType.ITEM_RESPONSE,
                timestamp=timezone.now(),
                skill=question.skill,
                question=question,
                module=question.assessment.module,
                response_correct=is_correct,
                mastery_at_event=profile.skill_mastery.get(question.skill.code),
                payload={"submitted_answer": answer, "source": "assessment_battery", "assessment_id": result.assessment_id},
            )

        total = len(result.raw_responses) or 1
        result.score_percent = round(100 * correct_count / total, 2)
        result.per_skill_scores = {
            code: round(100 * correct / attempted, 2) for code, (correct, attempted) in skill_totals.items()
        }
        result.save(update_fields=["score_percent", "per_skill_scores"])

        if result.raw_responses:
            regenerate_recommendations.delay(result.student_id)

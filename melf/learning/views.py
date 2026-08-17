"""
Learner-profile read endpoints and the "at-risk learner alerts" teacher
use case (Figure 3.4).
"""
from django.contrib.auth import get_user_model
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from melf_core.permissions import IsTeacherOrAdmin

from .models import LearnerProfile
from .serializers import LearnerProfileSerializer

User = get_user_model()


class LearnerProfileViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LearnerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = LearnerProfile.objects.select_related("student")
        if user.role == "student":
            return qs.filter(student=user)

        if user.role == "teacher":
            student_qs = User.objects.filter(role="student", school=user.school)
        elif user.role == "admin":
            student_qs = User.objects.filter(role="student")
        else:
            return qs.none()

        # A LearnerProfile is only created lazily on a student's first
        # interaction (learning/services.py). A teacher's "list of
        # assigned students" (Figure 3.4) must show every enrolled
        # student, including those with zero activity yet — so backfill
        # any missing profiles before returning the roster.
        existing_ids = set(qs.filter(student__in=student_qs).values_list("student_id", flat=True))
        missing = student_qs.exclude(id__in=existing_ids)
        LearnerProfile.objects.bulk_create([LearnerProfile(student=s) for s in missing], ignore_conflicts=True)

        return qs.filter(student__in=student_qs)

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        from .services import LearnerModelingService

        profile = LearnerModelingService().get_or_create_profile(request.user)
        return Response(LearnerProfileSerializer(profile).data)

    @action(detail=False, methods=["get"], url_path="at-risk", permission_classes=[IsTeacherOrAdmin])
    def at_risk(self, request):
        """GET /api/learning/profiles/at-risk/ — Teacher use case: 'viewing at-risk learner alerts'."""
        qs = self.get_queryset().filter(is_at_risk=True)
        return Response(LearnerProfileSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="stats", permission_classes=[IsTeacherOrAdmin])
    def stats(self, request):
        """
        GET /api/learning/profiles/stats/ — Administrator use case: 'view
        overall learner statistics' (also usable by teachers, scoped to
        their own school). Aggregates across whatever the requester's
        get_queryset() already scopes them to.
        """
        qs = self.get_queryset()
        total = qs.count()
        at_risk = qs.filter(is_at_risk=True).count()

        skill_totals: dict[str, list[float]] = {}
        for profile in qs:
            for code, mastery in profile.skill_mastery.items():
                skill_totals.setdefault(code, []).append(mastery)

        avg_mastery_by_skill = {
            code: round(sum(values) / len(values), 4) for code, values in skill_totals.items()
        }

        return Response(
            {
                "total_students": total,
                "at_risk_count": at_risk,
                "at_risk_percent": round(100 * at_risk / total, 1) if total else 0,
                "avg_mastery_by_skill": avg_mastery_by_skill,
            }
        )

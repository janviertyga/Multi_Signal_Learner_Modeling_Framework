"""
Recommendation API — Student use cases 'viewing recommendations' and
(indirectly) 'Update Learner Model' / 'Generate Explanation' (Figure 3.4).
"""
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from learning.services import LearnerModelingService

from .models import Recommendation
from .serializers import RecommendationSerializer
from .services import RecommendationService


class RecommendationViewSet(viewsets.ModelViewSet):
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "patch", "post", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        qs = Recommendation.objects.select_related("module", "module__skill", "learner_profile__student")
        if user.role == "student":
            return qs.filter(learner_profile__student=user)
        if user.role == "teacher":
            return qs.filter(learner_profile__student__school=user.school)
        return qs

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        """GET /api/recommendations/list/me/ — current pending recommendations for the logged-in student."""
        qs = self.get_queryset().filter(learner_profile__student=request.user, status="pending")
        return Response(RecommendationSerializer(qs, many=True).data)

    @action(detail=False, methods=["post"], url_path="me/refresh")
    def refresh(self, request):
        """POST /api/recommendations/list/me/refresh/ — force-regenerate recommendations synchronously."""
        profile = LearnerModelingService().get_or_create_profile(request.user)
        recs = RecommendationService().generate_and_persist(profile)
        return Response(RecommendationSerializer(recs, many=True).data)

"""
RecommendationService — persists RecommendationEngine output as
Recommendation rows and triggers the at-risk alert task (Section 3.5.5).
"""
from django.utils import timezone

from learning.models import LearnerProfile
from learning.tasks import push_at_risk_alert

from .engine import RecommendationEngine
from .models import Recommendation


class RecommendationService:
    def __init__(self, engine: RecommendationEngine | None = None):
        self.engine = engine or RecommendationEngine()

    def generate_and_persist(self, learner_profile: LearnerProfile) -> list[Recommendation]:
        scored = self.engine.generate(learner_profile)

        Recommendation.objects.filter(learner_profile=learner_profile, status="pending").update(status="dismissed")

        recommendations = []
        for rank, item in enumerate(scored, start=1):
            rec = Recommendation.objects.create(
                learner_profile=learner_profile,
                module=item.module,
                rank=rank,
                score=item.score,
                mastery_at_recommendation=item.mastery,
                explanation_text=item.explanation,
            )
            recommendations.append(rec)

        learner_profile.last_recommendation_at = timezone.now()
        learner_profile.save(update_fields=["last_recommendation_at"])

        if learner_profile.is_at_risk:
            push_at_risk_alert.delay(learner_profile.student_id, learner_profile.at_risk_skills)

        return recommendations

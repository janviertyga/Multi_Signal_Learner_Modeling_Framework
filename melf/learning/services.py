"""
LearnerModelingService — orchestrates the "learner modeling engine"
component of Section 3.5.6, sitting between the signal ingestion service
(interaction app) and the recommendation engine (recommendations app).

Implements the update half of the sequence described in Section 3.5.5:
"the [signal ingestion service] pass[es] them to the learner modeling
engine. The engine updates the learner's knowledge-state estimate..."
"""
from django.conf import settings
from django.utils import timezone

from content.models import Question
from .bkt import BKTEngine, BKTParams
from .models import LearnerProfile


class LearnerModelingService:
    def __init__(self, engine: BKTEngine | None = None):
        params = BKTParams(**settings.BKT_DEFAULT_PARAMS)
        self.engine = engine or BKTEngine(params)

    def get_or_create_profile(self, student) -> LearnerProfile:
        profile, _ = LearnerProfile.objects.get_or_create(student=student)
        return profile

    def record_response(self, student, question: Question, correct: bool) -> LearnerProfile:
        """
        Update the student's per-skill mastery estimate given one item
        response. This is the core "Update Learner Model" use case from
        Figure 3.4.
        """
        profile = self.get_or_create_profile(student)
        skill_code = question.skill.code

        prior_mastery = profile.skill_mastery.get(skill_code, self.engine.prior())
        posterior = self.engine.update(prior_mastery, correct)

        profile.skill_mastery[skill_code] = round(posterior, 4)
        profile.skill_opportunities[skill_code] = profile.skill_opportunities.get(skill_code, 0) + 1
        profile.refresh_risk_flags()
        profile.save()
        return profile

    def snapshot(self, student) -> dict:
        profile = self.get_or_create_profile(student)
        return {
            "skill_mastery": profile.skill_mastery,
            "is_at_risk": profile.is_at_risk,
            "at_risk_skills": profile.at_risk_skills,
            "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
        }

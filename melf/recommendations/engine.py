"""
RecommendationEngine — the "interpretable recommender with an explanation
generator" (Section 3.5.1, Layer 3) and the "content ranking and
sequencing component" + "explanation generator" of Figure 3.7
(Section 3.5.6).

Design choice, per the proposal: rank by proximity to the learner's
Zone-of-Proximal-Development difficulty band derived directly from the
transparent BKT mastery estimate, rather than an opaque collaborative-
filtering or deep model — "the explanation generator ... draw[s] on the
transparent parameters of the underlying BKT/IRT model rather than a
post-hoc approximation of an opaque model" (Section 3.5.6).
"""
from dataclasses import dataclass

from django.conf import settings
from django.db.models import Q

from content.models import Module
from learning.bkt import target_difficulty_band
from learning.models import LearnerProfile


@dataclass
class ScoredModule:
    module: Module
    score: float
    explanation: str
    mastery: float


class RecommendationEngine:
    def __init__(self, top_n: int = 3):
        self.top_n = top_n

    def _candidate_modules_for_skill(self, skill_code: str, target_band: int):
        return (
            Module.objects.filter(skill__code=skill_code)
            .exclude(difficulty__gt=target_band + 1)
            .order_by("difficulty")
        )

    def _score(self, module: Module, target_band: int) -> float:
        """Higher score = closer to the learner's ZPD band; simple, inspectable distance metric."""
        distance = abs(module.difficulty - target_band)
        return round(1.0 / (1.0 + distance), 4)

    def _explain(self, module: Module, mastery: float, target_band: int) -> str:
        mastery_pct = round(mastery * 100, 1)
        return (
            f"Recommended because your current estimated mastery of "
            f"'{module.skill.name}' is {mastery_pct}% (Bayesian Knowledge "
            f"Tracing estimate). This module is difficulty level "
            f"{module.difficulty}/5, matching your target learning band "
            f"(level {target_band}/5) — just beyond what you have already "
            f"mastered, consistent with the Zone of Proximal Development."
        )

    def generate(self, learner_profile: LearnerProfile, skills: list[str] | None = None) -> list[ScoredModule]:
        """
        Generate ranked, explained recommendations for a learner.
        If ``skills`` is not given, targets the learner's weakest skills
        (Section 3.5.6: "candidate items within the learner's estimated
        zone of proximal development").
        """
        target_skills = skills or [code for code, _ in learner_profile.weakest_skills(limit=3)]
        candidates: list[ScoredModule] = []

        for skill_code in target_skills:
            mastery = learner_profile.mastery_for(skill_code)
            target_band = target_difficulty_band(mastery)
            for module in self._candidate_modules_for_skill(skill_code, target_band):
                score = self._score(module, target_band)
                explanation = self._explain(module, mastery, target_band)
                candidates.append(ScoredModule(module=module, score=score, explanation=explanation, mastery=mastery))

        candidates.sort(key=lambda c: c.score, reverse=True)
        return candidates[: self.top_n]

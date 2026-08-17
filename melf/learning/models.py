"""
learning models — the "learner profile store" in the data layer
(Section 3.5.1, Layer 4). One LearnerProfile per student, continuously
updated by the BKT engine (learning/bkt.py) as described in Section 3.5.4:
"a Student ... has exactly one continuously updated Learner Profile."
"""
from django.conf import settings
from django.db import models

from django.conf import settings as django_settings


class LearnerProfile(models.Model):
    student = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learner_profile"
    )
    skill_mastery = models.JSONField(
        default=dict, blank=True,
        help_text="Mapping of skill_code -> current BKT mastery probability [0, 1].",
    )
    skill_opportunities = models.JSONField(
        default=dict, blank=True, help_text="Mapping of skill_code -> number of practice opportunities observed.",
    )
    is_at_risk = models.BooleanField(default=False)
    at_risk_skills = models.JSONField(default=list, blank=True)
    last_recommendation_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"LearnerProfile({self.student})"

    class Meta:
        ordering = ["student__username"]

    def mastery_for(self, skill_code: str) -> float:
        from django.conf import settings as s
        return self.skill_mastery.get(skill_code, s.BKT_DEFAULT_PARAMS["p_init"])

    def weakest_skills(self, limit: int = 3):
        """Return [(skill_code, mastery), ...] sorted ascending by mastery, weakest first."""
        items = sorted(self.skill_mastery.items(), key=lambda kv: kv[1])
        return items[:limit]

    def refresh_risk_flags(self):
        threshold = django_settings.AT_RISK_THRESHOLD
        at_risk = [code for code, m in self.skill_mastery.items() if m < threshold]
        self.at_risk_skills = at_risk
        self.is_at_risk = len(at_risk) > 0

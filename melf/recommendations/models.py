"""
recommendations models — implements the ERD relationship (Section 3.5.4):
"each Recommendation is generated from a specific Learner Profile and
references the Module being recommended, carrying an explanation_text
field that stores the human-readable reason for that recommendation —
the core mechanism supporting the system's interpretability requirement."
"""
from django.db import models


class Recommendation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        VIEWED = "viewed", "Viewed"
        COMPLETED = "completed", "Completed"
        DISMISSED = "dismissed", "Dismissed"

    learner_profile = models.ForeignKey(
        "learning.LearnerProfile", on_delete=models.CASCADE, related_name="recommendations"
    )
    module = models.ForeignKey(
        "content.Module", on_delete=models.CASCADE, related_name="recommendations"
    )
    rank = models.PositiveSmallIntegerField(default=1, help_text="1 = top-ranked recommendation in this batch.")
    score = models.FloatField(help_text="Ranking score used by the content ranking/sequencing component.")
    mastery_at_recommendation = models.FloatField(
        help_text="The learner's mastery estimate for the module's skill at the moment of recommendation."
    )
    explanation_text = models.TextField(
        help_text="Human-readable rationale, generated from the transparent BKT parameters (Section 3.5.6)."
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["rank", "-created_at"]

    def __str__(self):
        return f"Rec(#{self.rank}) {self.module.title} -> {self.learner_profile.student}"

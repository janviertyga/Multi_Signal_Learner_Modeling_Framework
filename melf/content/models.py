"""
content models — the "content repository" in the data layer (Section 3.5.1,
Layer 4) and the achievement-test item bank (Section 3.8.4 Table of
Specifications).
"""
from django.db import models


class Skill(models.Model):
    """
    A content domain / skill from the Table of Specifications (Table 3.3):
    Computing Concepts & Digital Literacy, Programming Fundamentals &
    Algorithms, Databases & Data Management, Networks & Connectivity,
    Digital Safety, Ethics & Society.

    This is the unit the BKT learner-modeling engine (Section 3.5.6)
    estimates a mastery probability for.
    """

    code = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    weight_percent = models.FloatField(
        default=0.0, help_text="Curricular weight from the Table of Specifications (Table 3.3)."
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Module(models.Model):
    """A unit of learning content that can be recommended to a student."""

    class BloomLevel(models.TextChoices):
        KNOWLEDGE = "knowledge", "Knowledge"
        COMPREHENSION = "comprehension", "Comprehension"
        APPLICATION = "application", "Application"
        ANALYSIS = "analysis", "Analysis"

    title = models.CharField(max_length=200)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="modules")
    bloom_level = models.CharField(max_length=15, choices=BloomLevel.choices, default=BloomLevel.KNOWLEDGE)
    difficulty = models.PositiveSmallIntegerField(
        default=3, help_text="1 (easiest) to 5 (hardest); used by the pacing/ZPD estimator (Section 3.5.6)."
    )
    summary = models.TextField(blank=True)
    estimated_minutes = models.PositiveSmallIntegerField(default=10)
    payload_kb = models.PositiveIntegerField(
        default=200, help_text="Approximate content payload size for bandwidth-aware compression (Section 3.5.1)."
    )
    prerequisite_modules = models.ManyToManyField("self", blank=True, symmetrical=False)

    class Meta:
        ordering = ["skill", "difficulty"]

    def __str__(self):
        return f"{self.title} [{self.skill.code} · L{self.difficulty}]"


class Assessment(models.Model):
    """
    One form of the achievement-test battery (pre-test, immediate
    post-test, delayed post-test) or a lightweight in-module formative
    check (Section 3.8.3b).
    """

    class AssessmentType(models.TextChoices):
        PRE_TEST = "pre_test", "Pre-test (baseline)"
        POST_TEST = "post_test", "Immediate post-test (endline)"
        DELAYED_POST_TEST = "delayed_post_test", "Delayed post-test (retention)"
        FORMATIVE = "formative", "Formative / in-module check"

    title = models.CharField(max_length=200)
    assessment_type = models.CharField(max_length=20, choices=AssessmentType.choices, default=AssessmentType.FORMATIVE)
    module = models.ForeignKey(
        Module, on_delete=models.CASCADE, related_name="assessments", null=True, blank=True
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.title} ({self.get_assessment_type_display()})"


class Question(models.Model):
    """
    An item in the achievement test battery / formative check, tagged with
    the skill and Bloom's-taxonomy cognitive level from the Table of
    Specifications (Table 3.3) so responses can update per-skill mastery.
    """

    class QuestionType(models.TextChoices):
        MULTIPLE_CHOICE = "mcq", "Multiple choice"
        SHORT_ANSWER = "short_answer", "Short answer"
        APPLIED = "applied", "Applied / practical"

    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="questions")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="questions")
    bloom_level = models.CharField(max_length=15, choices=Module.BloomLevel.choices)
    question_type = models.CharField(max_length=15, choices=QuestionType.choices, default=QuestionType.MULTIPLE_CHOICE)
    text = models.TextField()
    choices = models.JSONField(default=list, blank=True, help_text="List of choice strings for MCQ items.")
    correct_answer = models.CharField(max_length=500)
    difficulty = models.PositiveSmallIntegerField(default=3)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["assessment", "order"]

    def __str__(self):
        return f"Q{self.order} · {self.skill.code} · {self.assessment.title}"

    def is_correct(self, submitted_answer: str) -> bool:
        return str(submitted_answer).strip().lower() == str(self.correct_answer).strip().lower()

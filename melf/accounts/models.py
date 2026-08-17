"""
accounts models — School, Teacher, Student, Administrator.

Maps to the ERD (Figure 3.5, Section 3.5.4):
"A School has many Students and Teachers."
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class School(models.Model):
    """A pilot school (Section 3.3: 'two study sites')."""

    SITE_CHOICES = [
        ("urban", "Urban / high-connectivity site"),
        ("rural", "Rural / low-connectivity site"),
    ]

    name = models.CharField(max_length=200)
    site_type = models.CharField(max_length=10, choices=SITE_CHOICES, default="urban")
    district = models.CharField(max_length=100, blank=True)
    reb_school_code = models.CharField(
        max_length=50, blank=True,
        help_text="External identifier from the REB Schools Data Management System (SDMS).",
    )
    low_bandwidth_mode = models.BooleanField(
        default=False,
        help_text="Enables USSD/SMS fallback and aggressive payload compression (Section 3.5.1, Layer 1).",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_site_type_display()})"


class User(AbstractUser):
    """
    Custom user extending Django's AbstractUser with the role and school
    context needed by the four actors in the Use Case Diagram (Figure 3.4):
    Student, Teacher, Administrator, and (system actor) Recommendation Engine.
    """

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        TEACHER = "teacher", "Teacher"
        ADMIN = "admin", "School/REB Administrator"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="users", null=True, blank=True
    )
    anonymised_code = models.CharField(
        max_length=32, unique=True, null=True, blank=True,
        help_text=(
            "Pseudonymous participant code used in exported telemetry/analysis "
            "datasets (Section 3.8.7: Data Governance and Confidentiality)."
        ),
    )
    preferred_language = models.CharField(
        max_length=2, choices=[("en", "English"), ("rw", "Kinyarwanda")], default="en"
    )

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

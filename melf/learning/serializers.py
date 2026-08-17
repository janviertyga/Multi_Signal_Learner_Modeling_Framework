from rest_framework import serializers

from .models import LearnerProfile


class LearnerProfileSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = LearnerProfile
        fields = [
            "id", "student", "student_username", "skill_mastery", "skill_opportunities",
            "is_at_risk", "at_risk_skills", "last_recommendation_at", "updated_at",
        ]
        read_only_fields = fields

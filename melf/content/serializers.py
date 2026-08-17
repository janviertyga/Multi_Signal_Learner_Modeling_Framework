from rest_framework import serializers

from .models import Assessment, Module, Question, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "code", "name", "weight_percent"]


class ModuleSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)

    class Meta:
        model = Module
        fields = [
            "id", "title", "skill", "skill_name", "bloom_level", "difficulty",
            "summary", "estimated_minutes", "payload_kb", "prerequisite_modules",
        ]


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "assessment", "skill", "bloom_level", "question_type", "text", "choices", "difficulty", "order"]
        # correct_answer intentionally excluded from the read payload sent to students


class QuestionWithAnswerSerializer(QuestionSerializer):
    """Used only for teacher/admin views where seeing the answer key is appropriate."""

    class Meta(QuestionSerializer.Meta):
        fields = QuestionSerializer.Meta.fields + ["correct_answer"]


class AssessmentSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Assessment
        fields = ["id", "title", "assessment_type", "module", "questions"]

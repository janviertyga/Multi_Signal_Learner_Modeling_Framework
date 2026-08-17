from rest_framework import serializers

from content.serializers import ModuleSerializer

from .models import Recommendation


class RecommendationSerializer(serializers.ModelSerializer):
    module_detail = ModuleSerializer(source="module", read_only=True)

    class Meta:
        model = Recommendation
        fields = [
            "id", "learner_profile", "module", "module_detail", "rank", "score",
            "mastery_at_recommendation", "explanation_text", "status", "created_at",
        ]
        read_only_fields = [f for f in fields if f != "status"]

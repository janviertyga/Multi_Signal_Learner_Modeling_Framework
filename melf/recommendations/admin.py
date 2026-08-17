from django.contrib import admin

from .models import Recommendation


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ("learner_profile", "module", "rank", "score", "status", "created_at")
    list_filter = ("status",)

from django.contrib import admin

from .models import LearnerProfile


@admin.register(LearnerProfile)
class LearnerProfileAdmin(admin.ModelAdmin):
    list_display = ("student", "is_at_risk", "updated_at")
    list_filter = ("is_at_risk",)
    readonly_fields = ("updated_at",)

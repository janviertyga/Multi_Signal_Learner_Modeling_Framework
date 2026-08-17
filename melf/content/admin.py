from django.contrib import admin

from .models import Assessment, Module, Question, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "weight_percent")


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "skill", "difficulty", "bloom_level", "estimated_minutes", "payload_kb")
    list_filter = ("skill", "difficulty", "bloom_level")
    search_fields = ("title",)


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("title", "assessment_type", "module")
    list_filter = ("assessment_type",)
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "skill", "bloom_level", "difficulty")
    list_filter = ("skill", "bloom_level")

from rest_framework import viewsets

from melf_core.permissions import ReadOnlyOrTeacherAdmin

from .models import Assessment, Module, Question, Skill
from .serializers import AssessmentSerializer, ModuleSerializer, QuestionSerializer, SkillSerializer


class SkillViewSet(viewsets.ModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [ReadOnlyOrTeacherAdmin]


class ModuleViewSet(viewsets.ModelViewSet):
    queryset = Module.objects.select_related("skill").all()
    serializer_class = ModuleSerializer
    permission_classes = [ReadOnlyOrTeacherAdmin]
    filterset_fields = ["skill", "difficulty"]


class AssessmentViewSet(viewsets.ModelViewSet):
    queryset = Assessment.objects.prefetch_related("questions").all()
    serializer_class = AssessmentSerializer
    permission_classes = [ReadOnlyOrTeacherAdmin]


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.select_related("skill", "assessment").all()
    serializer_class = QuestionSerializer
    permission_classes = [ReadOnlyOrTeacherAdmin]

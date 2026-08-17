from rest_framework.routers import DefaultRouter

from .views import AssessmentViewSet, ModuleViewSet, QuestionViewSet, SkillViewSet

router = DefaultRouter()
router.register("skills", SkillViewSet, basename="skill")
router.register("modules", ModuleViewSet, basename="module")
router.register("assessments", AssessmentViewSet, basename="assessment")
router.register("questions", QuestionViewSet, basename="question")

urlpatterns = router.urls

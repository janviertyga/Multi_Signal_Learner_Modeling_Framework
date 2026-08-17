from rest_framework.routers import DefaultRouter

from .views import AssessmentResultViewSet, InteractionLogViewSet

router = DefaultRouter()
router.register("logs", InteractionLogViewSet, basename="interactionlog")
router.register("results", AssessmentResultViewSet, basename="assessmentresult")

urlpatterns = router.urls

from rest_framework.routers import DefaultRouter

from .views import LearnerProfileViewSet

router = DefaultRouter()
router.register("profiles", LearnerProfileViewSet, basename="learnerprofile")

urlpatterns = router.urls

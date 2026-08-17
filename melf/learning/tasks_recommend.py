"""
Celery task wrapper to (re)generate recommendations asynchronously after a
learner-model update, keeping the synchronous API response fast while the
heavier ranking pass runs in the background (Section 3.5.5).
"""
from celery import shared_task


@shared_task
def regenerate_recommendations(student_id: int):
    from django.contrib.auth import get_user_model

    from recommendations.services import RecommendationService
    from .services import LearnerModelingService

    User = get_user_model()
    student = User.objects.get(pk=student_id)
    profile = LearnerModelingService().get_or_create_profile(student)
    recs = RecommendationService().generate_and_persist(profile)
    return {"student_id": student_id, "recommendation_count": len(recs)}

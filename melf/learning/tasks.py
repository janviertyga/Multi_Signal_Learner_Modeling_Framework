"""
Celery tasks (Section 3.6.3): asynchronous learner-model updates and
at-risk flag pushes to the teacher dashboard, run off the request/response
path so student-facing recommendation latency is not blocked (Section 3.5.5:
"A parallel, asynchronous branch pushes at-risk flags and progress summaries
to the teacher dashboard ... without blocking the student-facing response.").
"""
import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task
def push_at_risk_alert(student_id: int, at_risk_skills: list[str]):
    """
    Push an at-risk notification to the teacher dashboard. This prototype
    logs the alert; a production deployment would fan this out over a
    websocket/notification channel to connected teacher dashboards.
    """
    logger.info("AT-RISK ALERT · student_id=%s · skills=%s", student_id, at_risk_skills)
    return {"student_id": student_id, "at_risk_skills": at_risk_skills}

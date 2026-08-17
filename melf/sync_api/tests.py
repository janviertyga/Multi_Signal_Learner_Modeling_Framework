import uuid
from datetime import datetime, timezone as dt_timezone

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from content.models import Assessment, Question, Skill
from interaction.models import InteractionLog

from .models import SyncedEvent

User = get_user_model()


@pytest.mark.django_db
class TestDeltaSync:
    @pytest.fixture
    def student(self):
        return User.objects.create_user(username="offline_stu", password="pw12345!", role="student")

    @pytest.fixture
    def question(self):
        skill = Skill.objects.create(code="digital_safety", name="Digital Safety, Ethics & Society")
        assessment = Assessment.objects.create(title="Quiz", assessment_type="formative")
        return Question.objects.create(
            assessment=assessment, skill=skill, bloom_level="knowledge",
            text="Q?", choices=["A", "B"], correct_answer="A", difficulty=1, order=1,
        )

    @pytest.fixture
    def client(self, student):
        client = APIClient()
        client.force_authenticate(user=student)
        return client

    def _event(self, question):
        return {
            "client_event_id": str(uuid.uuid4()),
            "event_type": "item_response",
            "question_id": question.id,
            "submitted_answer": "A",
            "response_latency_ms": 2000,
            "timestamp": datetime.now(dt_timezone.utc).isoformat(),
        }

    def test_batch_events_are_applied(self, client, question):
        event = self._event(question)
        resp = client.post("/api/sync/delta/", {"device_id": "dev-1", "events": [event]}, format="json")
        assert resp.status_code == 200
        body = resp.json()
        assert event["client_event_id"] in body["applied"]
        assert InteractionLog.objects.filter(synced_from_offline=True).count() == 1
        assert SyncedEvent.objects.count() == 1

    def test_duplicate_event_id_is_skipped(self, client, question):
        event = self._event(question)
        client.post("/api/sync/delta/", {"device_id": "dev-1", "events": [event]}, format="json")
        resp = client.post("/api/sync/delta/", {"device_id": "dev-1", "events": [event]}, format="json")
        body = resp.json()
        assert body["applied"] == []
        assert event["client_event_id"] in body["skipped_duplicates"]
        assert InteractionLog.objects.filter(synced_from_offline=True).count() == 1

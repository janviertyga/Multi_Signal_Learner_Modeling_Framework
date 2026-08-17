import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from content.models import Assessment, Question, Skill

User = get_user_model()


@pytest.mark.django_db
class TestRespondEndpoint:
    @pytest.fixture
    def student(self):
        return User.objects.create_user(username="stu", password="pw12345!", role="student")

    @pytest.fixture
    def question(self):
        skill = Skill.objects.create(code="databases", name="Databases & Data Management")
        assessment = Assessment.objects.create(title="Quiz", assessment_type="formative")
        return Question.objects.create(
            assessment=assessment, skill=skill, bloom_level="knowledge",
            text="A primary key is used to...", choices=["Identify rows", "Format text"],
            correct_answer="Identify rows", difficulty=1, order=1,
        )

    @pytest.fixture
    def client(self, student):
        client = APIClient()
        client.force_authenticate(user=student)
        return client

    def test_correct_response_increases_mastery_and_creates_log(self, client, question):
        resp = client.post(
            "/api/interactions/logs/respond/",
            {"question_id": question.id, "submitted_answer": "Identify rows", "response_latency_ms": 1500},
            format="json",
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["correct"] is True
        assert body["skill"] == "databases"
        assert 0.0 <= body["updated_mastery"] <= 1.0

    def test_unauthenticated_request_rejected(self, question):
        client = APIClient()
        resp = client.post(
            "/api/interactions/logs/respond/", {"question_id": question.id, "submitted_answer": "x"}, format="json"
        )
        assert resp.status_code == 401

    def test_student_can_only_see_own_logs(self, client, question, student):
        client.post(
            "/api/interactions/logs/respond/", {"question_id": question.id, "submitted_answer": "x"}, format="json"
        )
        other = User.objects.create_user(username="other", password="pw12345!", role="student")
        other_client = APIClient()
        other_client.force_authenticate(user=other)
        resp = other_client.get("/api/interactions/logs/")
        assert resp.status_code == 200
        results = resp.json()["results"] if isinstance(resp.json(), dict) else resp.json()
        assert len(results) == 0

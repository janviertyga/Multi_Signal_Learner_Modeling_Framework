"""
Tests for the BKT learner-modeling engine and LearnerModelingService.

Covers: (a) the pure BKT recursion in isolation (learning/bkt.py), so its
correctness can be audited independently of Django, and (b) the service
layer that persists mastery updates to a LearnerProfile.
"""
import pytest
from django.contrib.auth import get_user_model

from content.models import Assessment, Question, Skill
from .bkt import BKTEngine, BKTParams, target_difficulty_band
from .models import LearnerProfile
from .services import LearnerModelingService

User = get_user_model()


class TestBKTEngine:
    def test_prior_matches_p_init(self):
        engine = BKTEngine(BKTParams(p_init=0.3))
        assert engine.prior() == 0.3

    def test_correct_response_increases_mastery(self):
        engine = BKTEngine()
        prior = 0.3
        posterior = engine.update(prior, correct=True)
        assert posterior > prior

    def test_incorrect_response_decreases_mastery(self):
        engine = BKTEngine()
        prior = 0.6
        posterior = engine.update(prior, correct=False)
        assert posterior < prior

    def test_mastery_is_bounded(self):
        engine = BKTEngine()
        mastery = 0.5
        for _ in range(50):
            mastery = engine.update(mastery, correct=True)
            assert 0.0 <= mastery <= 1.0

    def test_repeated_correct_responses_converge_upward(self):
        engine = BKTEngine()
        trajectory = engine.replay([True] * 10)
        assert trajectory[-1] > trajectory[0]
        assert all(trajectory[i] <= trajectory[i + 1] + 1e-9 for i in range(len(trajectory) - 1))

    def test_invalid_params_rejected(self):
        with pytest.raises(ValueError):
            BKTEngine(BKTParams(p_slip=1.5)).params.validate()


class TestTargetDifficultyBand:
    @pytest.mark.parametrize(
        "mastery,expected",
        [(0.0, 1), (0.19, 1), (0.20, 2), (0.5, 3), (0.7, 4), (0.9, 5), (1.0, 5)],
    )
    def test_bands(self, mastery, expected):
        assert target_difficulty_band(mastery) == expected


@pytest.mark.django_db
class TestLearnerModelingService:
    @pytest.fixture
    def student(self):
        return User.objects.create_user(username="stu1", password="x", role="student")

    @pytest.fixture
    def question(self):
        skill = Skill.objects.create(code="networks", name="Networks & Connectivity")
        assessment = Assessment.objects.create(title="Quiz", assessment_type="formative")
        return Question.objects.create(
            assessment=assessment, skill=skill, bloom_level="knowledge",
            text="Q?", choices=["A", "B"], correct_answer="A", difficulty=1, order=1,
        )

    def test_creates_profile_on_first_response(self, student, question):
        service = LearnerModelingService()
        assert not LearnerProfile.objects.filter(student=student).exists()
        profile = service.record_response(student, question, correct=True)
        assert LearnerProfile.objects.filter(student=student).exists()
        assert "networks" in profile.skill_mastery

    def test_opportunity_count_increments(self, student, question):
        service = LearnerModelingService()
        service.record_response(student, question, correct=True)
        profile = service.record_response(student, question, correct=False)
        assert profile.skill_opportunities["networks"] == 2

    def test_at_risk_flag_set_below_threshold(self, student, question, settings):
        settings.AT_RISK_THRESHOLD = 0.9  # force at-risk for any realistic mastery
        service = LearnerModelingService()
        profile = service.record_response(student, question, correct=True)
        assert profile.is_at_risk is True
        assert "networks" in profile.at_risk_skills


@pytest.mark.django_db
class TestRosterBackfill:
    """A teacher's 'list of assigned students' must include students who
    haven't answered anything yet, not just ones with an existing profile."""

    def test_teacher_roster_includes_students_with_no_activity(self):
        from rest_framework.test import APIClient
        from accounts.models import School

        school = School.objects.create(name="Test School")
        teacher = User.objects.create_user(username="t1", password="x", role="teacher", school=school)
        active_student = User.objects.create_user(username="active_stu", password="x", role="student", school=school)
        idle_student = User.objects.create_user(username="idle_stu", password="x", role="student", school=school)

        skill = Skill.objects.create(code="networks", name="Networks & Connectivity")
        assessment = Assessment.objects.create(title="Q", assessment_type="formative")
        question = Question.objects.create(
            assessment=assessment, skill=skill, bloom_level="knowledge",
            text="Q?", choices=["A", "B"], correct_answer="A", difficulty=1, order=1,
        )
        LearnerModelingService().record_response(active_student, question, correct=True)
        # idle_student has never answered anything — no LearnerProfile row exists yet

        client = APIClient()
        client.force_authenticate(user=teacher)
        resp = client.get("/api/learning/profiles/")
        assert resp.status_code == 200
        usernames = {row["student_username"] for row in resp.json()["results"]}
        assert usernames == {"active_stu", "idle_stu"}


@pytest.mark.django_db
class TestStatsEndpoint:
    @pytest.fixture
    def admin(self):
        return User.objects.create_user(username="admin1", password="x", role="admin", is_staff=True)

    @pytest.fixture
    def teacher(self):
        return User.objects.create_user(username="teacher1", password="x", role="teacher")

    @pytest.fixture
    def student(self):
        return User.objects.create_user(username="student1", password="x", role="student")

    @pytest.fixture
    def question(self):
        skill = Skill.objects.create(code="networks", name="Networks & Connectivity")
        assessment = Assessment.objects.create(title="Quiz", assessment_type="formative")
        return Question.objects.create(
            assessment=assessment, skill=skill, bloom_level="knowledge",
            text="Q?", choices=["A", "B"], correct_answer="A", difficulty=1, order=1,
        )

    def test_stats_requires_teacher_or_admin(self, student):
        from rest_framework.test import APIClient

        client = APIClient()
        client.force_authenticate(user=student)
        resp = client.get("/api/learning/profiles/stats/")
        assert resp.status_code == 403

    def test_stats_aggregates_across_profiles(self, admin, question):
        from rest_framework.test import APIClient

        service = LearnerModelingService()
        s1 = User.objects.create_user(username="s1", password="x", role="student")
        s2 = User.objects.create_user(username="s2", password="x", role="student")
        service.record_response(s1, question, correct=True)
        service.record_response(s2, question, correct=False)

        client = APIClient()
        client.force_authenticate(user=admin)
        resp = client.get("/api/learning/profiles/stats/")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total_students"] == 2
        assert "networks" in body["avg_mastery_by_skill"]

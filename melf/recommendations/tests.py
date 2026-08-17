import pytest
from django.contrib.auth import get_user_model

from content.models import Module, Skill
from learning.models import LearnerProfile

from .engine import RecommendationEngine
from .services import RecommendationService

User = get_user_model()


@pytest.mark.django_db
class TestRecommendationEngine:
    @pytest.fixture
    def skill(self):
        return Skill.objects.create(code="programming_fundamentals", name="Programming Fundamentals & Algorithms")

    @pytest.fixture
    def modules(self, skill):
        return [
            Module.objects.create(title=f"Module L{d}", skill=skill, difficulty=d) for d in range(1, 6)
        ]

    @pytest.fixture
    def profile(self, skill, modules):
        student = User.objects.create_user(username="s1", password="x", role="student")
        return LearnerProfile.objects.create(student=student, skill_mastery={skill.code: 0.5})

    def test_generates_recommendations_within_zpd(self, profile, modules):
        engine = RecommendationEngine(top_n=3)
        results = engine.generate(profile, skills=["programming_fundamentals"])
        assert len(results) > 0
        # mastery 0.5 -> target band 3; top-ranked module should be exactly band 3
        assert results[0].module.difficulty == 3

    def test_explanation_is_human_readable_and_cites_mastery(self, profile, modules):
        engine = RecommendationEngine(top_n=1)
        result = engine.generate(profile, skills=["programming_fundamentals"])[0]
        assert "50.0%" in result.explanation
        assert "Bayesian Knowledge Tracing" in result.explanation

    def test_no_candidates_for_unknown_skill_returns_empty(self, profile):
        engine = RecommendationEngine()
        results = engine.generate(profile, skills=["nonexistent_skill"])
        assert results == []


@pytest.mark.django_db
class TestRecommendationService:
    @pytest.fixture
    def profile(self):
        skill = Skill.objects.create(code="networks", name="Networks & Connectivity")
        Module.objects.create(title="Net L2", skill=skill, difficulty=2)
        student = User.objects.create_user(username="s2", password="x", role="student")
        return LearnerProfile.objects.create(student=student, skill_mastery={"networks": 0.25})

    def test_generate_and_persist_creates_ranked_rows(self, profile):
        service = RecommendationService()
        recs = service.generate_and_persist(profile)
        assert len(recs) >= 1
        assert recs[0].rank == 1
        assert recs[0].explanation_text

    def test_regeneration_dismisses_old_pending_recommendations(self, profile):
        service = RecommendationService()
        first_batch = service.generate_and_persist(profile)
        second_batch = service.generate_and_persist(profile)
        for rec in first_batch:
            rec.refresh_from_db()
            assert rec.status == "dismissed"
        for rec in second_batch:
            assert rec.status == "pending"

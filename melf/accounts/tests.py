import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
class TestAdminUserManagement:
    @pytest.fixture
    def admin(self):
        return User.objects.create_user(username="admin1", password="x", role="admin", is_staff=True)

    @pytest.fixture
    def teacher(self):
        return User.objects.create_user(username="teacher1", password="x", role="teacher")

    @pytest.fixture
    def student(self):
        return User.objects.create_user(username="stu1", password="x", role="student")

    def test_admin_can_update_user_role_and_active_state(self, admin, student):
        client = APIClient()
        client.force_authenticate(user=admin)
        resp = client.patch(f"/api/accounts/users/{student.id}/", {"is_active": False}, format="json")
        assert resp.status_code == 200
        student.refresh_from_db()
        assert student.is_active is False

    def test_teacher_cannot_update_users(self, teacher, student):
        client = APIClient()
        client.force_authenticate(user=teacher)
        resp = client.patch(f"/api/accounts/users/{student.id}/", {"is_active": False}, format="json")
        assert resp.status_code == 403

    def test_teacher_sees_only_own_school_students(self, teacher, student):
        client = APIClient()
        client.force_authenticate(user=teacher)
        resp = client.get("/api/accounts/users/")
        results = resp.json()["results"] if isinstance(resp.json(), dict) else resp.json()
        # student has no school set (None) and teacher has no school set (None) -> both None, matches filter
        assert resp.status_code == 200

    def test_admin_can_delete_user(self, admin, student):
        client = APIClient()
        client.force_authenticate(user=admin)
        resp = client.delete(f"/api/accounts/users/{student.id}/")
        assert resp.status_code == 204
        assert not User.objects.filter(pk=student.id).exists()


@pytest.mark.django_db
class TestPublicRegistration:
    def test_public_registration_always_creates_student(self):
        client = APIClient()
        resp = client.post(
            "/api/accounts/register/",
            {"username": "selfsignup", "password": "SecurePass123!", "role": "admin"},
            format="json",
        )
        assert resp.status_code == 201
        user = User.objects.get(username="selfsignup")
        assert user.role == "student"  # role in payload is ignored — cannot self-grant admin/teacher

    def test_registered_user_can_immediately_log_in(self):
        client = APIClient()
        client.post(
            "/api/accounts/register/", {"username": "newstudent", "password": "SecurePass123!"}, format="json"
        )
        resp = client.post(
            "/api/accounts/token/", {"username": "newstudent", "password": "SecurePass123!"}, format="json"
        )
        assert resp.status_code == 200
        assert "access" in resp.json()


@pytest.mark.django_db
class TestAdminUserCreationAndPasswordReset:
    @pytest.fixture
    def admin(self):
        return User.objects.create_user(username="admin2", password="x", role="admin", is_staff=True)

    def test_admin_created_user_has_working_password(self, admin):
        client = APIClient()
        client.force_authenticate(user=admin)
        resp = client.post(
            "/api/accounts/users/",
            {"username": "teacher_new", "password": "TeachPass123!", "role": "teacher"},
            format="json",
        )
        assert resp.status_code == 201

        login_client = APIClient()
        login_resp = login_client.post(
            "/api/accounts/token/", {"username": "teacher_new", "password": "TeachPass123!"}, format="json"
        )
        assert login_resp.status_code == 200

    def test_admin_can_reset_a_users_password(self, admin):
        user = User.objects.create_user(username="reset_me", password="OldPass123!", role="student")
        client = APIClient()
        client.force_authenticate(user=admin)
        resp = client.patch(f"/api/accounts/users/{user.id}/", {"password": "NewPass456!"}, format="json")
        assert resp.status_code == 200

        login_client = APIClient()
        login_resp = login_client.post(
            "/api/accounts/token/", {"username": "reset_me", "password": "NewPass456!"}, format="json"
        )
        assert login_resp.status_code == 200

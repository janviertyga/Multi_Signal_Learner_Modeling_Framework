from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from melf_core.permissions import IsAdmin

from .models import School, User
from .serializers import (
    AdminCreateUserSerializer,
    AdminUserSerializer,
    RegisterSerializer,
    SchoolSerializer,
    UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    """Public sign-up used for the pilot on-boarding of students/teachers by an administrator."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    """GET /api/accounts/me/ — the logged-in user's own profile (Use Case: Login)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [IsAdmin]


class UserViewSet(viewsets.ModelViewSet):
    """
    Administrator use case: 'managing users' (Figure 3.4). Students and
    teachers get a read-only, scoped view; admins get full CRUD over
    every account (role changes, deactivation, school reassignment).
    """

    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_serializer_class(self):
        if self.request.user.is_authenticated and self.request.user.role == "admin":
            return AdminCreateUserSerializer if self.action == "create" else AdminUserSerializer
        return UserSerializer

    def get_permissions(self):
        if self.request.method in ("POST", "PATCH", "DELETE"):
            return [IsAdmin()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related("school").all().order_by("username")
        if user.role == "student":
            return qs.filter(pk=user.pk)
        if user.role == "teacher":
            return qs.filter(school=user.school, role="student")
        return qs  # admin sees everyone

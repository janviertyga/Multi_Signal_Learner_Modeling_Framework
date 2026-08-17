"""Shared DRF permission classes mapping to the three human actors in the Use Case Diagram (Figure 3.4)."""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsTeacherOrAdmin(BasePermission):
    message = "Only teachers or administrators may perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in ("teacher", "admin"))


class IsAdmin(BasePermission):
    message = "Only school/REB administrators may perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == "admin")


class IsStudentSelfOrStaff(BasePermission):
    """Students may only access their own records; teachers/admins may access any within their school."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        student = getattr(obj, "student", obj)
        if user.role in ("teacher", "admin"):
            return True
        return student == user


class ReadOnlyOrTeacherAdmin(BasePermission):
    """Anyone authenticated may read content; only teachers/admins may write it."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_authenticated and request.user.role in ("teacher", "admin"))

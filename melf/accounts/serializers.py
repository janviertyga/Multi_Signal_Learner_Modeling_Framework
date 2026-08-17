from rest_framework import serializers

from .models import School, User


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "site_type", "district", "reb_school_code", "low_bandwidth_mode"]


class UserSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source="school.name", read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "role", "school", "school_name",
            "anonymised_code", "preferred_language",
        ]
        read_only_fields = ["role", "anonymised_code"]


class AdminUserSerializer(serializers.ModelSerializer):
    """Full read/update user representation — admin-only (user management use case, Figure 3.4)."""

    school_name = serializers.CharField(source="school.name", read_only=True)
    password = serializers.CharField(write_only=True, required=False, min_length=8, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "role", "school", "school_name",
            "anonymised_code", "preferred_language", "is_active", "date_joined", "password",
        ]
        read_only_fields = ["date_joined"]

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        instance = super().update(instance, validated_data)
        if password:
            instance.set_password(password)
            instance.save(update_fields=["password"])
        return instance


class RegisterSerializer(serializers.ModelSerializer):
    """
    Public self-registration. Deliberately does NOT expose `role` as
    settable — role is forced to 'student' in the view. Anyone hitting
    this endpoint anonymously must not be able to grant themselves
    teacher/admin access.
    """

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "username", "password", "first_name", "last_name", "school", "preferred_language"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(role=User.Role.STUDENT, **validated_data)
        user.set_password(password)
        user.save()
        return user


class AdminCreateUserSerializer(serializers.ModelSerializer):
    """Admin-only user creation — the only place `role` (incl. teacher/admin) may be set on creation."""

    password = serializers.CharField(write_only=True, min_length=8)
    school_name = serializers.CharField(source="school.name", read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "password", "first_name", "last_name", "role", "school", "school_name",
            "anonymised_code", "preferred_language", "is_active",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import School, User


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "site_type", "district", "low_bandwidth_mode")
    list_filter = ("site_type", "low_bandwidth_mode")
    search_fields = ("name", "reb_school_code")


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "role", "school", "is_staff")
    list_filter = ("role", "school")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("MELF profile", {"fields": ("role", "school", "anonymised_code", "preferred_language")}),
    )

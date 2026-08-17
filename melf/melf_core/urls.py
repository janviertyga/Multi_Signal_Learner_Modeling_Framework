"""
melf_core URL configuration — the API gateway routing table (Section 3.5.1, Layer 2).
"""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(request):
    return JsonResponse({"status": "ok", "service": "melf-prototype"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    path("api/accounts/", include("accounts.urls")),
    path("api/content/", include("content.urls")),
    path("api/interactions/", include("interaction.urls")),
    path("api/learning/", include("learning.urls")),
    path("api/recommendations/", include("recommendations.urls")),
    path("api/sync/", include("sync_api.urls")),
]

from django.urls import path

from .views import DeltaSyncView

urlpatterns = [
    path("delta/", DeltaSyncView.as_view(), name="delta-sync"),
]

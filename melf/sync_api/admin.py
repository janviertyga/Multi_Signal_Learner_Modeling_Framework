from django.contrib import admin

from .models import SyncedEvent


@admin.register(SyncedEvent)
class SyncedEventAdmin(admin.ModelAdmin):
    list_display = ("student", "client_event_id", "device_id", "processed_at")

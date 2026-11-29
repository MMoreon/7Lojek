from django.contrib import admin

from .models import MissedRequest


@admin.register(MissedRequest)
class MissedRequestAdmin(admin.ModelAdmin):
    list_display = ("requested_dish", "branch", "raw_query", "created_at")
    list_filter = ("branch", "created_at")
    search_fields = ("requested_dish", "raw_query")
    readonly_fields = ("branch", "requested_dish", "raw_query", "created_at")

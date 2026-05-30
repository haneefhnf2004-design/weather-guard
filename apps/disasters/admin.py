from django.contrib import admin

from .models import DisasterEvent


@admin.register(DisasterEvent)
class DisasterEventAdmin(admin.ModelAdmin):
    list_display = (
        'external_id', 'title', 'event_type', 'severity',
        'source', 'event_date', 'is_active', 'fetched_at',
    )
    list_filter = ('event_type', 'severity', 'source', 'is_active')
    search_fields = ('external_id', 'title', 'description')
    readonly_fields = ('fetched_at',)
    ordering = ('-event_date',)
    date_hierarchy = 'event_date'

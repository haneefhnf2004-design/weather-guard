from django.contrib import admin

from .models import AlertNotification


@admin.register(AlertNotification)
class AlertNotificationAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'user',
        'alert_type',
        'severity',
        'city',
        'is_read',
        'email_sent',
        'push_sent',
        'created_at',
    )
    list_filter = ('alert_type', 'severity', 'is_read', 'email_sent', 'push_sent')
    search_fields = ('title', 'message', 'city', 'user__username', 'user__email')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'temperature_unit',
        'language',
        'default_city',
        'dark_mode',
        'email_alerts',
        'push_notifications',
        'created_at',
        'updated_at',
    )
    list_filter = ('temperature_unit', 'dark_mode', 'email_alerts', 'push_notifications')
    search_fields = ('user__username', 'user__email', 'default_city')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user',)

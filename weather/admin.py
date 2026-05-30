from django.contrib import admin

from .models import APIRequestLog, WeatherCache


@admin.register(WeatherCache)
class WeatherCacheAdmin(admin.ModelAdmin):
    list_display = ('cache_key', 'fetched_at', 'is_stale', 'is_expired')
    list_filter = ('is_stale',)
    search_fields = ('cache_key',)
    readonly_fields = ('fetched_at', 'is_expired')


@admin.register(APIRequestLog)
class APIRequestLogAdmin(admin.ModelAdmin):
    list_display = ('endpoint', 'method', 'status_code', 'latency_ms', 'ip_address', 'user', 'timestamp')
    list_filter = ('method', 'status_code')
    search_fields = ('endpoint', 'ip_address', 'user__username')
    readonly_fields = ('endpoint', 'method', 'status_code', 'latency_ms', 'ip_address', 'user', 'timestamp')
    ordering = ('-timestamp',)

from django.conf import settings
from django.db import models
from django.utils import timezone


class WeatherCache(models.Model):
    cache_key = models.CharField(max_length=255, unique=True, db_index=True)
    # cache_key format: "current:{city_slug}" or "forecast:{city_slug}:{days}"
    data = models.JSONField()
    fetched_at = models.DateTimeField(auto_now=True)
    is_stale = models.BooleanField(default=False)

    class Meta:
        db_table = 'weather_cache'

    @property
    def is_expired(self) -> bool:
        return (timezone.now() - self.fetched_at).total_seconds() > 600  # 10 minutes

    def __str__(self):
        return f"WeatherCache({self.cache_key})"


class APIRequestLog(models.Model):
    endpoint = models.CharField(max_length=255)
    method = models.CharField(max_length=10)
    status_code = models.IntegerField()
    latency_ms = models.IntegerField()
    ip_address = models.GenericIPAddressField(null=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='api_request_logs',
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_api_request_log'
        ordering = ['-timestamp']
        indexes = [models.Index(fields=['-timestamp'], name='api_req_log_timestamp_idx')]

    def __str__(self):
        return f"APIRequestLog({self.method} {self.endpoint} {self.status_code})"

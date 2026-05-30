from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class AlertNotification(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    ALERT_TYPE_CHOICES = [
        ('heavy_rain', 'Heavy Rain'),
        ('flood', 'Flood'),
        ('earthquake', 'Earthquake'),
        ('tsunami', 'Tsunami'),
        ('extreme_heat', 'Extreme Heat'),
        ('poor_aqi', 'Poor Air Quality'),
        ('wildfire', 'Wildfire'),
        ('storm', 'Storm'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=50, choices=ALERT_TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    city = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    push_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alerts_notification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
        ]

    def __str__(self):
        return f"[{self.severity.upper()}] {self.title} ({self.user})"

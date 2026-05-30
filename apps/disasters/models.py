from django.db import models


class DisasterEvent(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    TYPE_CHOICES = [
        ('earthquake', 'Earthquake'),
        ('flood', 'Flood'),
        ('cyclone', 'Cyclone'),
        ('hurricane', 'Hurricane'),
        ('wildfire', 'Wildfire'),
        ('landslide', 'Landslide'),
        ('tsunami', 'Tsunami'),
        ('volcanic', 'Volcanic Eruption'),
        ('drought', 'Drought'),
    ]

    external_id = models.CharField(max_length=255, unique=True)
    title = models.CharField(max_length=500)
    event_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    latitude = models.FloatField()
    longitude = models.FloatField()
    description = models.TextField(blank=True)
    source = models.CharField(max_length=50)  # 'usgs', 'nasa_firms', 'gdacs'
    source_url = models.URLField(blank=True)
    event_date = models.DateTimeField()
    fetched_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'disasters_event'
        indexes = [
            models.Index(fields=['event_type', 'severity']),
            models.Index(fields=['event_date']),
            models.Index(fields=['latitude', 'longitude']),
        ]

    def __str__(self):
        return f"{self.get_event_type_display()} – {self.title} ({self.get_severity_display()})"

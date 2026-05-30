from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    TEMPERATURE_UNIT_CHOICES = [
        ('C', 'Celsius'),
        ('F', 'Fahrenheit'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    temperature_unit = models.CharField(
        max_length=1,
        choices=TEMPERATURE_UNIT_CHOICES,
        default='C',
    )
    language = models.CharField(max_length=10, default='en')
    default_city = models.CharField(max_length=100, blank=True)
    dark_mode = models.BooleanField(default=False)
    email_alerts = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    profile_photo = models.ImageField(
        upload_to='profile_photos/',
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'accounts_userprofile'

    def __str__(self):
        return f"Profile of {self.user.username}"

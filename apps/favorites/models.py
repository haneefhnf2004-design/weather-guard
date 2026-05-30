from django.contrib.auth.models import User
from django.db import models


class SavedLocation(models.Model):
    CATEGORY_CHOICES = [
        ('favorite_city', 'Favorite City'),
        ('tourist_destination', 'Favorite Tourist Destination'),
        ('disaster_watch', 'Disaster Watch Region'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='saved_locations',
    )
    city = models.CharField(max_length=100)
    country_code = models.CharField(max_length=5)
    latitude = models.FloatField()
    longitude = models.FloatField()
    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default='favorite_city',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'favorites_savedlocation'
        unique_together = [('user', 'city', 'country_code')]

    def __str__(self):
        return f"{self.user.username} – {self.city} ({self.country_code})"

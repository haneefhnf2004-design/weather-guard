from django.db import models


class HistoricalClimate(models.Model):
    city = models.CharField(max_length=100, db_index=True)
    country_code = models.CharField(max_length=5)
    month = models.IntegerField()  # 1-12
    avg_temp_c = models.FloatField()
    min_temp_c = models.FloatField()
    max_temp_c = models.FloatField()
    avg_rainfall_mm = models.FloatField()
    avg_humidity_pct = models.FloatField()
    avg_sunshine_hours = models.FloatField()
    data_source = models.CharField(max_length=100, default='seeded')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'historical_climate'
        unique_together = [('city', 'month')]

    def __str__(self):
        return f"HistoricalClimate({self.city}, month={self.month})"


class TravelRecommendation(models.Model):
    city = models.CharField(max_length=100, db_index=True)
    country_code = models.CharField(max_length=5)
    month = models.IntegerField()  # 1-12
    travel_score = models.IntegerField()  # 0-100
    season_label = models.CharField(max_length=20)  # 'peak', 'shoulder', 'off-peak'
    beach_suitability = models.CharField(max_length=20)
    hiking_suitability = models.CharField(max_length=20)
    sightseeing_suitability = models.CharField(max_length=20)
    summary = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'historical_travel_recommendation'
        unique_together = [('city', 'month')]

    def __str__(self):
        return f"TravelRecommendation({self.city}, month={self.month})"

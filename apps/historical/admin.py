from django.contrib import admin

from .models import HistoricalClimate, TravelRecommendation


@admin.register(HistoricalClimate)
class HistoricalClimateAdmin(admin.ModelAdmin):
    list_display = ('city', 'country_code', 'month', 'avg_temp_c', 'avg_rainfall_mm', 'data_source', 'updated_at')
    list_filter = ('country_code', 'month', 'data_source')
    search_fields = ('city', 'country_code')
    ordering = ('city', 'month')


@admin.register(TravelRecommendation)
class TravelRecommendationAdmin(admin.ModelAdmin):
    list_display = ('city', 'country_code', 'month', 'travel_score', 'season_label', 'updated_at')
    list_filter = ('country_code', 'month', 'season_label')
    search_fields = ('city', 'country_code')
    ordering = ('city', 'month')

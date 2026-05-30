from django.contrib import admin

from .models import SavedLocation


@admin.register(SavedLocation)
class SavedLocationAdmin(admin.ModelAdmin):
    list_display = ('user', 'city', 'country_code', 'category', 'created_at')
    list_filter = ('category',)
    search_fields = ('user__username', 'city', 'country_code')
    ordering = ('-created_at',)

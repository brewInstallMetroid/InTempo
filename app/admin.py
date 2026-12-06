from django.contrib import admin
from .models import Challenge, DailyChallenge
# Register your models here.

admin.site.register(Challenge)

@admin.register(DailyChallenge)
class DailyChallengeAdmin(admin.ModelAdmin):
    list_display = ("date", "challenge")
    ordering     = ("-date",)

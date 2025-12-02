from django.contrib import admin
from .models import Registration

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("participant", "event", "date_registered", "confirmed")
    list_filter = ("confirmed", "event")
    search_fields = ("participant__username", "event__titre")

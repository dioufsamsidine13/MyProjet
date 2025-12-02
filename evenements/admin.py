from django.contrib import admin
from .models import Event

class EventAdmin(admin.ModelAdmin):
    list_display = ('titre', 'date', 'lieu', 'organisateur', 'valide', 'status')
    list_filter = ('valide', 'status', 'categorie')
    search_fields = ('titre', 'lieu', 'description')
    actions = ['approve_events']

    def approve_events(self, request, queryset):
        queryset.update(status=Event.STATUS_APPROVED, valide=True)
    approve_events.short_description = "Valider les événements sélectionnés"

admin.site.register(Event, EventAdmin)

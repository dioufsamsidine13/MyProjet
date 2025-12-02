from django.urls import path
from . import views

app_name = "registrations"

urlpatterns = [
    path("my/", views.my_registrations, name="my_registrations"),
    path("event/<int:event_id>/register/", views.register_for_event, name="register_for_event"),
    path("event/<int:event_id>/participants/", views.participants_list, name="participants_list"),
    path("event/<int:event_id>/export_pdf/", views.export_participants_pdf, name="export_participants_pdf"),
]

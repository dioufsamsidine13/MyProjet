from django.urls import path
from . import views

app_name = "evenements"

urlpatterns = [
    path("", views.event_list, name="event_list"),
    path("my/", views.my_events, name="my_events"),
    path("create/", views.event_create, name="event_create"),
    path("<int:event_id>/", views.event_detail, name="event_detail"),
    path("<int:event_id>/edit/", views.event_update, name="event_update"),
    path("<int:event_id>/delete/", views.event_delete, name="event_delete"),
    path('<int:event_id>/confirmer-suppression/', views.confirm_delete, name='confirm_delete'),
    path('pending/', views.pending_events, name='pending_events'),
    path('approve/<int:event_id>/', views.event_approve, name='event_approve'),
    path('reject/<int:event_id>/', views.event_reject, name='event_reject'),
    

]



    

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_index, name='index'),
    path('get_stats/', views.get_stats, name='get_stats'),
    path('get_chart_data/', views.get_chart_data, name='get_chart_data'),
    path('get_participants_event_data/', views.get_participants_event_data, name='get_participants_event_data'),
    path('get_participants_category_data/', views.get_participants_category_data, name='get_participants_category_data'),
    path('filter_events/', views.filter_events, name='filter_events'),
    path('search-suggestions/', views.search_suggestions, name='search_suggestions'),
]

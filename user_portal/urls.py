from django.urls import path
from . import views

app_name = 'user_portal'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('saved-research/', views.saved_research_view, name='saved_research'),
    path('saved-research/remove-paper/<int:paper_id>/', views.remove_paper_bookmark_view, name='remove_paper_bookmark'),
    path('saved-research/remove-article/<int:article_id>/', views.remove_article_bookmark_view, name='remove_article_bookmark'),
    path('download-history/', views.download_history_view, name='download_history'),
    path('event-registrations/', views.event_registrations_view, name='event_registrations'),
    path('event-registrations/cancel/<int:registration_id>/', views.cancel_event_registration_view, name='cancel_registration'),
    path('learning-history/', views.learning_history_view, name='learning_history'),
    path('notifications/', views.notifications_view, name='notifications'),
]

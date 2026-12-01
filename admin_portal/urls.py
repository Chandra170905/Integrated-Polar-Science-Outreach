from django.urls import path
from . import views

app_name = 'admin_portal'

urlpatterns = [
    path('', views.admin_dashboard_view, name='dashboard'),
    
    # Users
    path('users/', views.user_list_view, name='user_list'),
    path('users/<int:user_id>/toggle-active/', views.toggle_user_active_view, name='toggle_user_active'),
    path('users/<int:user_id>/change-role/', views.change_user_role_view, name='change_user_role'),
    path('users/<int:user_id>/delete/', views.delete_user_view, name='delete_user'),

    # Research
    path('research/', views.research_list_view, name='research_list'),
    path('research/create/', views.research_create_view, name='research_create'),
    path('research/<int:paper_id>/edit/', views.research_edit_view, name='research_edit'),
    path('research/<int:paper_id>/delete/', views.research_delete_view, name='research_delete'),

    # Articles
    path('articles/', views.articles_list_view, name='articles_list'),
    path('articles/create/', views.article_create_view, name='article_create'),
    path('articles/<int:article_id>/edit/', views.article_edit_view, name='article_edit'),
    path('articles/<int:article_id>/delete/', views.article_delete_view, name='article_delete'),

    # Events
    path('events/', views.events_list_view, name='events_list'),
    path('events/create/', views.event_create_view, name='event_create'),
    path('events/<int:event_id>/registrations/', views.event_registrations_view, name='event_registrations'),
    path('events/<int:event_id>/delete/', views.event_delete_view, name='event_delete'),

    # Messages
    path('messages/', views.contact_messages_view, name='contact_messages'),
    path('messages/<int:message_id>/toggle-read/', views.message_mark_read_view, name='message_mark_read'),
    path('messages/<int:message_id>/delete/', views.message_delete_view, name='message_delete'),

    # Announcements & Settings
    path('announcements/', views.announcements_view, name='announcements'),
    path('announcements/<int:announcement_id>/toggle/', views.toggle_announcement_view, name='toggle_announcement'),
    path('announcements/<int:announcement_id>/delete/', views.delete_announcement_view, name='delete_announcement'),
]

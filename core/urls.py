from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('knowledge-hub/', views.knowledge_hub_view, name='knowledge_hub'),
    path('search/', views.global_search_view, name='search'),
    path('newsletter/subscribe/', views.newsletter_subscribe_view, name='newsletter_subscribe'),
]

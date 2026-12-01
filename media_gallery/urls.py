from django.urls import path
from . import views

app_name = 'media_gallery'

urlpatterns = [
    path('', views.media_list_view, name='media_list'),
    path('<slug:slug>/', views.media_detail_view, name='media_detail'),
]

from django.urls import path
from . import views

app_name = 'education'

urlpatterns = [
    path('', views.education_list_view, name='education_list'),
    path('resource/<slug:slug>/download/', views.download_resource_view, name='download_resource'),
    path('quiz/<slug:slug>/', views.quiz_detail_view, name='quiz_detail'),
]

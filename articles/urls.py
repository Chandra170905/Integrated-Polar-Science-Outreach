from django.urls import path
from . import views

app_name = 'articles'

urlpatterns = [
    path('', views.article_list_view, name='article_list'),
    path('<slug:slug>/', views.article_detail_view, name='article_detail'),
    path('<slug:slug>/bookmark/', views.toggle_article_bookmark_view, name='toggle_bookmark'),
]

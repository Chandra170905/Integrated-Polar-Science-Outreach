from django.urls import path
from . import views

app_name = 'research'

urlpatterns = [
    path('', views.paper_list_view, name='paper_list'),
    path('<slug:slug>/', views.paper_detail_view, name='paper_detail'),
    path('<slug:slug>/download/', views.download_paper_pdf_view, name='download_paper'),
    path('<slug:slug>/bookmark/', views.toggle_bookmark_view, name='toggle_bookmark'),
]

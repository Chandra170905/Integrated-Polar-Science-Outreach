"""
URL configuration for polar_portal project.
Integrated Polar Science Outreach, Knowledge Repository and Media Dissemination Portal
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as accounts_views

urlpatterns = [
    # Technical Django Built-in Admin
    path('django-admin/', admin.site.urls),

    # Direct Auth Shortcuts
    path('login/', accounts_views.login_view, name='login'),
    path('login/admin/', accounts_views.admin_login_view, name='admin_login'),
    path('register/', accounts_views.register_view, name='register'),
    path('register/admin/', accounts_views.admin_register_view, name='admin_register'),
    path('logout/', accounts_views.logout_view, name='logout'),

    # Core Public Website (Home, About, Knowledge Hub, Search)
    path('', include('core.urls')),

    # Accounts
    path('accounts/', include('accounts.urls')),

    # Research Knowledge Repository
    path('research/', include('research.urls')),

    # Scientific Articles & Polar News
    path('articles/', include('articles.urls')),

    # Media & Expedition Gallery
    path('gallery/', include('media_gallery.urls')),

    # Education & Outreach
    path('education/', include('education.urls')),

    # Conferences, Webinars & Events
    path('events/', include('events.urls')),

    # Contact & Institutional Dissemination
    path('contact/', include('contact.urls')),

    # User Portal (Authenticated Scholars & General Users)
    path('portal/', include('user_portal.urls')),

    # Custom Admin Mission Control Portal
    path('admin-portal/', include('admin_portal.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

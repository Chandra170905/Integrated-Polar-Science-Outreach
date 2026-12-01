from core.models import Announcement
from research.models import ResearchCategory, ResearchPaper, ResearchBookmark
from articles.models import Article
from events.models import Event
from user_portal.models import Notification
from admin_portal.models import PortalSystemConfig


def portal_context(request):
    """Global context available across all templates."""
    context = {}
    
    # Active Announcement
    try:
        context['latest_announcement'] = Announcement.objects.filter(is_active=True).first()
    except Exception:
        context['latest_announcement'] = None

    # Categories for navbar dropdown
    try:
        context['nav_research_categories'] = ResearchCategory.objects.all()[:8]
    except Exception:
        context['nav_research_categories'] = []

    # System configuration
    try:
        config = PortalSystemConfig.objects.first()
        if not config:
            config = PortalSystemConfig.objects.create()
        context['site_config'] = config
    except Exception:
        context['site_config'] = None

    # Authenticated user specific counts
    if request.user.is_authenticated:
        try:
            context['unread_notifications_count'] = Notification.objects.filter(user=request.user, is_read=False).count()
            context['user_bookmarks_count'] = ResearchBookmark.objects.filter(user=request.user).count()
        except Exception:
            context['unread_notifications_count'] = 0
            context['user_bookmarks_count'] = 0
    else:
        context['unread_notifications_count'] = 0
        context['user_bookmarks_count'] = 0

    return context

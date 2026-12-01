from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from research.models import ResearchPaper, ResearchBookmark, DownloadLog
from articles.models import Article, ArticleBookmark
from events.models import Event, EventRegistration
from education.models import EducationalResource, QuizAttempt
from user_portal.models import Notification
from core.models import Announcement


@login_required
def dashboard_view(request):
    """User Portal Dashboard Overview."""
    user = request.user
    
    # User metrics
    saved_papers_count = user.paper_bookmarks.count()
    saved_articles_count = user.article_bookmarks.count()
    total_bookmarks = saved_papers_count + saved_articles_count
    registered_events_count = EventRegistration.objects.filter(user=user, status=EventRegistration.STATUS_CONFIRMED).count()
    downloads_count = user.downloads.count()
    quizzes_taken_count = user.quiz_attempts.count()

    # Recent activity
    recent_bookmarks = user.paper_bookmarks.select_related('paper', 'paper__category')[:4]
    upcoming_registrations = EventRegistration.objects.filter(
        user=user,
        status=EventRegistration.STATUS_CONFIRMED
    ).select_related('event').order_by('event__start_date')[:3]
    recent_downloads = user.downloads.select_related('paper').order_by('-downloaded_at')[:4]
    recent_notifications = user.portal_notifications.order_by('-created_at')[:5]

    # Recommendations
    recommended_papers = ResearchPaper.objects.filter(is_published=True).order_by('-downloads_count')[:3]
    recommended_resources = EducationalResource.objects.filter(is_featured=True)[:2]
    active_announcements = Announcement.objects.filter(is_active=True)[:2]

    context = {
        'user': user,
        'saved_papers_count': saved_papers_count,
        'saved_articles_count': saved_articles_count,
        'total_bookmarks': total_bookmarks,
        'registered_events_count': registered_events_count,
        'downloads_count': downloads_count,
        'quizzes_taken_count': quizzes_taken_count,
        'recent_bookmarks': recent_bookmarks,
        'upcoming_registrations': upcoming_registrations,
        'recent_downloads': recent_downloads,
        'recent_notifications': recent_notifications,
        'recommended_papers': recommended_papers,
        'recommended_resources': recommended_resources,
        'active_announcements': active_announcements,
        'title': 'User Portal Dashboard | Polar Science'
    }
    return render(request, 'user_portal/dashboard.html', context)


@login_required
def saved_research_view(request):
    """Manage bookmarked research papers and scientific articles."""
    paper_bookmarks = request.user.paper_bookmarks.select_related('paper', 'paper__category').all()
    article_bookmarks = request.user.article_bookmarks.select_related('article', 'article__category').all()

    context = {
        'paper_bookmarks': paper_bookmarks,
        'article_bookmarks': article_bookmarks,
        'title': 'My Saved Research & Bookmarks'
    }
    return render(request, 'user_portal/saved_research.html', context)


@login_required
def remove_paper_bookmark_view(request, paper_id):
    """Removes a paper bookmark from the user portal."""
    bookmark = get_object_or_404(ResearchBookmark, user=request.user, paper_id=paper_id)
    title = bookmark.paper.title
    bookmark.delete()
    messages.info(request, f'Removed "{title[:40]}..." from your bookmarks.')
    return redirect('user_portal:saved_research')


@login_required
def remove_article_bookmark_view(request, article_id):
    """Removes an article bookmark from the user portal."""
    bookmark = get_object_or_404(ArticleBookmark, user=request.user, article_id=article_id)
    title = bookmark.article.title
    bookmark.delete()
    messages.info(request, f'Removed "{title[:40]}..." from your bookmarks.')
    return redirect('user_portal:saved_research')


@login_required
def download_history_view(request):
    """List of all research papers downloaded by the authenticated user."""
    downloads = request.user.downloads.select_related('paper', 'paper__category').order_by('-downloaded_at')

    context = {
        'downloads': downloads,
        'title': 'My Download History | Polar Science Portal'
    }
    return render(request, 'user_portal/download_history.html', context)


@login_required
def event_registrations_view(request):
    """List of conferences, webinars, and events the user has registered for."""
    registrations = EventRegistration.objects.filter(user=request.user).select_related('event').order_by('-registered_at')

    context = {
        'registrations': registrations,
        'title': 'My Event Registrations | Polar Science Portal'
    }
    return render(request, 'user_portal/event_registrations.html', context)


@login_required
def cancel_event_registration_view(request, registration_id):
    """Cancels an existing event registration."""
    reg = get_object_or_404(EventRegistration, id=registration_id, user=request.user)
    reg.status = EventRegistration.STATUS_CANCELLED
    reg.save()
    messages.info(request, f'Cancelled registration for "{reg.event.title}".')
    return redirect('user_portal:event_registrations')


@login_required
def learning_history_view(request):
    """List of quiz attempts, scores, and downloadable study modules."""
    attempts = request.user.quiz_attempts.select_related('quiz').order_by('-completed_at')

    context = {
        'attempts': attempts,
        'title': 'My Learning Resources & Quiz Progress'
    }
    return render(request, 'user_portal/learning_history.html', context)


@login_required
def notifications_view(request):
    """View and manage user notifications."""
    notifications = request.user.portal_notifications.order_by('-created_at')

    # Mark all as read if requested
    if request.GET.get('mark_all_read') == '1':
        notifications.filter(is_read=False).update(is_read=True)
        messages.success(request, "All notifications marked as read.")
        return redirect('user_portal:notifications')

    context = {
        'notifications': notifications,
        'title': 'Notifications & Dispatches | Polar Science Portal'
    }
    return render(request, 'user_portal/notifications.html', context)

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import Q
from django.contrib import messages
from core.models import Announcement, PolarMetric, NewsletterSubscriber
from research.models import ResearchCategory, ResearchPaper
from articles.models import Article, ArticleCategory
from media_gallery.models import MediaItem, MediaCategory
from education.models import EducationalResource, Quiz
from events.models import Event


def home_view(request):
    """Home page rendering hero, featured research, news, media, events, and metrics."""
    announcements = Announcement.objects.filter(is_active=True)[:2]
    featured_papers = ResearchPaper.objects.filter(is_published=True, is_featured=True)[:3]
    if not featured_papers.exists():
        featured_papers = ResearchPaper.objects.filter(is_published=True)[:3]

    latest_articles = Article.objects.filter(is_published=True, article_type=Article.TYPE_SCIENTIFIC)[:3]
    latest_news = Article.objects.filter(is_published=True, article_type=Article.TYPE_NEWS)[:3]
    
    featured_media = MediaItem.objects.all()[:6]
    featured_education = EducationalResource.objects.filter(is_featured=True)[:3]
    if not featured_education.exists():
        featured_education = EducationalResource.objects.all()[:3]
        
    upcoming_events = Event.objects.filter(status=Event.STATUS_UPCOMING).order_by('start_date')[:3]
    
    metrics = PolarMetric.objects.all()
    categories = ResearchCategory.objects.all()[:6]
    active_quizzes = Quiz.objects.filter(is_active=True)[:2]

    context = {
        'announcements': announcements,
        'featured_papers': featured_papers,
        'latest_articles': latest_articles,
        'latest_news': latest_news,
        'featured_media': featured_media,
        'featured_education': featured_education,
        'upcoming_events': upcoming_events,
        'metrics': metrics,
        'categories': categories,
        'active_quizzes': active_quizzes,
        'title': 'Integrated Polar Science Outreach & Knowledge Repository'
    }
    return render(request, 'home.html', context)


def about_view(request):
    """About Us page explaining portal vision, missions, polar science importance, and institutions."""
    metrics = PolarMetric.objects.all()
    context = {
        'metrics': metrics,
        'title': 'About the Portal | Polar Science Outreach & Knowledge Repository'
    }
    return render(request, 'about.html', context)


def knowledge_hub_view(request):
    """Polar Science Knowledge Hub categorizing research by domain."""
    categories = ResearchCategory.objects.all()
    selected_slug = request.GET.get('category')
    
    selected_category = None
    category_papers = None
    category_articles = None
    
    if selected_slug:
        selected_category = ResearchCategory.objects.filter(slug=selected_slug).first()
        if selected_category:
            category_papers = ResearchPaper.objects.filter(category=selected_category, is_published=True)[:6]
            category_articles = Article.objects.filter(category__name__icontains=selected_category.name, is_published=True)[:6]

    context = {
        'categories': categories,
        'selected_category': selected_category,
        'category_papers': category_papers,
        'category_articles': category_articles,
        'title': 'Polar Science Knowledge Hub | Research Domains'
    }
    return render(request, 'knowledge_hub.html', context)


def global_search_view(request):
    """Global search across papers, articles, media, education, and events."""
    query = request.GET.get('q', '').strip()
    category_filter = request.GET.get('category', '').strip()
    
    papers = []
    articles = []
    media_items = []
    education_items = []
    events_items = []
    
    if query:
        papers = ResearchPaper.objects.filter(
            Q(title__icontains=query) |
            Q(abstract__icontains=query) |
            Q(authors__icontains=query) |
            Q(keywords__icontains=query) |
            Q(doi__icontains=query),
            is_published=True
        )[:15]

        articles = Article.objects.filter(
            Q(title__icontains=query) |
            Q(excerpt__icontains=query) |
            Q(content__icontains=query) |
            Q(author_name__icontains=query),
            is_published=True
        )[:15]

        media_items = MediaItem.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query) |
            Q(expedition_name__icontains=query)
        )[:15]

        education_items = EducationalResource.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(subject_area__icontains=query)
        )[:15]

        events_items = Event.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query) |
            Q(keynote_speakers__icontains=query)
        )[:15]

    total_results = len(papers) + len(articles) + len(media_items) + len(education_items) + len(events_items)

    context = {
        'query': query,
        'papers': papers,
        'articles': articles,
        'media_items': media_items,
        'education_items': education_items,
        'events_items': events_items,
        'total_results': total_results,
        'title': f'Search Results for "{query}" | Polar Science Portal'
    }
    return render(request, 'search_results.html', context)


def newsletter_subscribe_view(request):
    """Handles newsletter email subscription."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        interest = request.POST.get('interest_area', 'all').strip()

        if not email or '@' not in email:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Please provide a valid email address.'}, status=400)
            messages.error(request, 'Please provide a valid email address.')
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        subscriber, created = NewsletterSubscriber.objects.get_or_create(
            email=email,
            defaults={'interest_area': interest, 'is_active': True}
        )

        if not created and not subscriber.is_active:
            subscriber.is_active = True
            subscriber.save()

        msg = "Thank you for subscribing to Polar Science Dispatches and updates!" if created else "You are already subscribed to our scientific bulletins."
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'success', 'message': msg})
        
        messages.success(request, msg)
        return redirect(request.META.get('HTTP_REFERER', 'home'))

    return redirect('home')

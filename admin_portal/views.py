import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.db.models import Count, Q
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator

from accounts.models import User
from research.models import ResearchPaper, ResearchCategory, DownloadLog
from articles.models import Article, ArticleCategory
from media_gallery.models import MediaItem, MediaCategory
from education.models import EducationalResource, Quiz, QuizAttempt
from events.models import Event, EventRegistration
from contact.models import ContactMessage
from core.models import Announcement, PolarMetric, NewsletterSubscriber
from admin_portal.models import AdminActivityLog, PortalSystemConfig

User = get_user_model()


def staff_check(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@user_passes_test(staff_check, login_url='accounts:login')
def admin_dashboard_view(request):
    """Custom Administrative Dashboard with KPI metrics, charts, and activity logs."""
    total_users = User.objects.count()
    total_papers = ResearchPaper.objects.count()
    total_articles = Article.objects.count()
    total_media = MediaItem.objects.count()
    total_education = EducationalResource.objects.count()
    total_events = Event.objects.count()
    total_messages = ContactMessage.objects.count()
    unread_messages = ContactMessage.objects.filter(is_read=False).count()
    total_registrations = EventRegistration.objects.count()
    total_subscribers = NewsletterSubscriber.objects.count()

    # Chart 1: User personas breakdown
    role_counts = User.objects.values('role').annotate(count=Count('role')).order_by('role')
    role_labels = []
    role_data = []
    role_dict = dict(User.ROLE_CHOICES)
    for rc in role_counts:
        role_labels.append(role_dict.get(rc['role'], rc['role'].title()))
        role_data.append(rc['count'])

    # Chart 2: Research papers per category
    cat_counts = ResearchCategory.objects.annotate(paper_count=Count('papers')).order_by('-paper_count')[:6]
    cat_labels = [c.name for c in cat_counts]
    cat_data = [c.paper_count for c in cat_counts]

    # Chart 3: Top attended events
    event_counts = Event.objects.annotate(reg_count=Count('registrations')).order_by('-reg_count')[:5]
    event_labels = [e.title[:25] + ('...' if len(e.title) > 25 else '') for e in event_counts]
    event_data = [e.reg_count for e in event_counts]

    # Recent items
    recent_users = User.objects.order_by('-date_joined')[:5]
    recent_papers = ResearchPaper.objects.order_by('-created_at')[:5]
    recent_messages = ContactMessage.objects.order_by('-created_at')[:5]
    recent_logs = AdminActivityLog.objects.order_by('-timestamp')[:6]

    context = {
        'total_users': total_users,
        'total_papers': total_papers,
        'total_articles': total_articles,
        'total_media': total_media,
        'total_education': total_education,
        'total_events': total_events,
        'total_messages': total_messages,
        'unread_messages': unread_messages,
        'total_registrations': total_registrations,
        'total_subscribers': total_subscribers,
        'role_labels_json': json.dumps(role_labels),
        'role_data_json': json.dumps(role_data),
        'cat_labels_json': json.dumps(cat_labels),
        'cat_data_json': json.dumps(cat_data),
        'event_labels_json': json.dumps(event_labels),
        'event_data_json': json.dumps(event_data),
        'recent_users': recent_users,
        'recent_papers': recent_papers,
        'recent_messages': recent_messages,
        'recent_logs': recent_logs,
        'title': 'Admin Mission Control | Polar Science Portal'
    }
    return render(request, 'admin_portal/dashboard.html', context)


# ==========================================
# USER MANAGEMENT
# ==========================================
@user_passes_test(staff_check, login_url='accounts:login')
def user_list_view(request):
    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', '').strip()
    users = User.objects.all().order_by('-date_joined')

    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(institution__icontains=query)
        )

    if role_filter:
        users = users.filter(role=role_filter)

    paginator = Paginator(users, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'selected_role': role_filter,
        'role_choices': User.ROLE_CHOICES,
        'title': 'User Management | Admin Portal'
    }
    return render(request, 'admin_portal/users.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def toggle_user_active_view(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        messages.error(request, "You cannot deactivate your own administrative account.")
        return redirect('admin_portal:user_list')

    target_user.is_active = not target_user.is_active
    target_user.save()
    status_str = "activated" if target_user.is_active else "deactivated"
    AdminActivityLog.objects.create(
        admin_user=request.user,
        action=f"User {status_str.title()}",
        target_model="User",
        target_id=str(target_user.id),
        details=f"Status changed to {status_str} for user {target_user.username}"
    )
    messages.success(request, f"User {target_user.username} has been {status_str}.")
    return redirect('admin_portal:user_list')


@user_passes_test(staff_check, login_url='accounts:login')
def change_user_role_view(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        new_role = request.POST.get('role')
        is_staff_val = request.POST.get('is_staff') == '1'
        if new_role in dict(User.ROLE_CHOICES):
            target_user.role = new_role
            target_user.is_staff = is_staff_val
            target_user.save()
            AdminActivityLog.objects.create(
                admin_user=request.user,
                action="User Role Updated",
                target_model="User",
                target_id=str(target_user.id),
                details=f"Role changed to {new_role}, is_staff={is_staff_val}"
            )
            messages.success(request, f"Updated role and permissions for {target_user.username}.")
    return redirect('admin_portal:user_list')


@user_passes_test(staff_check, login_url='accounts:login')
def delete_user_view(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        messages.error(request, "You cannot delete your own administrative account.")
        return redirect('admin_portal:user_list')

    username = target_user.username
    target_user.delete()
    AdminActivityLog.objects.create(
        admin_user=request.user,
        action="User Deleted",
        target_model="User",
        target_id=str(user_id),
        details=f"Permanently deleted account {username}"
    )
    messages.info(request, f"User {username} was permanently deleted.")
    return redirect('admin_portal:user_list')


# ==========================================
# RESEARCH MANAGEMENT
# ==========================================
@user_passes_test(staff_check, login_url='accounts:login')
def research_list_view(request):
    papers = ResearchPaper.objects.all().order_by('-created_at')
    categories = ResearchCategory.objects.all()

    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()

    if query:
        papers = papers.filter(
            Q(title__icontains=query) |
            Q(authors__icontains=query) |
            Q(doi__icontains=query)
        )
    if category_slug:
        papers = papers.filter(category__slug=category_slug)

    paginator = Paginator(papers, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'selected_category': category_slug,
        'title': 'Research Papers Management | Admin Portal'
    }
    return render(request, 'admin_portal/research_list.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def research_create_view(request):
    categories = ResearchCategory.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        authors = request.POST.get('authors', '').strip()
        category_id = request.POST.get('category')
        institution = request.POST.get('institution', '').strip()
        pub_date = request.POST.get('publication_date')
        journal_name = request.POST.get('journal_name', '').strip()
        doi = request.POST.get('doi', '').strip()
        abstract = request.POST.get('abstract', '').strip()
        keywords = request.POST.get('keywords', '').strip()
        dataset_url = request.POST.get('dataset_url', '').strip()
        is_featured = request.POST.get('is_featured') == '1'
        pdf_file = request.FILES.get('pdf_file')

        if not title or not authors or not category_id or not pub_date or not abstract:
            messages.error(request, "Please fill in all required research metadata.")
            return render(request, 'admin_portal/research_form.html', {'categories': categories, 'action': 'Create'})

        cat = get_object_or_404(ResearchCategory, id=category_id)
        paper = ResearchPaper.objects.create(
            title=title,
            authors=authors,
            author_user=request.user,
            category=cat,
            institution=institution,
            publication_date=pub_date,
            journal_name=journal_name,
            doi=doi,
            abstract=abstract,
            keywords=keywords,
            dataset_url=dataset_url,
            is_featured=is_featured,
            is_published=True,
            pdf_file=pdf_file
        )
        AdminActivityLog.objects.create(
            admin_user=request.user,
            action="Research Uploaded",
            target_model="ResearchPaper",
            target_id=str(paper.id),
            details=f"Uploaded paper '{paper.title[:50]}'"
        )
        messages.success(request, f"Research Paper '{paper.title}' successfully published to the repository.")
        return redirect('admin_portal:research_list')

    return render(request, 'admin_portal/research_form.html', {'categories': categories, 'action': 'Create', 'title': 'Upload Research Paper'})


@user_passes_test(staff_check, login_url='accounts:login')
def research_edit_view(request, paper_id):
    paper = get_object_or_404(ResearchPaper, id=paper_id)
    categories = ResearchCategory.objects.all()

    if request.method == 'POST':
        paper.title = request.POST.get('title', '').strip()
        paper.authors = request.POST.get('authors', '').strip()
        cat_id = request.POST.get('category')
        if cat_id:
            paper.category = get_object_or_404(ResearchCategory, id=cat_id)
        paper.institution = request.POST.get('institution', '').strip()
        if request.POST.get('publication_date'):
            paper.publication_date = request.POST.get('publication_date')
        paper.journal_name = request.POST.get('journal_name', '').strip()
        paper.doi = request.POST.get('doi', '').strip()
        paper.abstract = request.POST.get('abstract', '').strip()
        paper.keywords = request.POST.get('keywords', '').strip()
        paper.dataset_url = request.POST.get('dataset_url', '').strip()
        paper.is_featured = request.POST.get('is_featured') == '1'
        paper.is_published = request.POST.get('is_published') == '1'
        if 'pdf_file' in request.FILES:
            paper.pdf_file = request.FILES['pdf_file']

        paper.save()
        AdminActivityLog.objects.create(
            admin_user=request.user,
            action="Research Edited",
            target_model="ResearchPaper",
            target_id=str(paper.id),
            details=f"Updated metadata for '{paper.title[:50]}'"
        )
        messages.success(request, f"Research Paper '{paper.title}' updated.")
        return redirect('admin_portal:research_list')

    return render(request, 'admin_portal/research_form.html', {'paper': paper, 'categories': categories, 'action': 'Edit', 'title': f'Edit Research Paper'})


@user_passes_test(staff_check, login_url='accounts:login')
def research_delete_view(request, paper_id):
    paper = get_object_or_404(ResearchPaper, id=paper_id)
    title = paper.title
    paper.delete()
    AdminActivityLog.objects.create(
        admin_user=request.user,
        action="Research Deleted",
        target_model="ResearchPaper",
        target_id=str(paper_id),
        details=f"Deleted paper '{title[:50]}'"
    )
    messages.info(request, f"Research paper '{title}' deleted.")
    return redirect('admin_portal:research_list')


# ==========================================
# ARTICLES & NEWS MANAGEMENT
# ==========================================
@user_passes_test(staff_check, login_url='accounts:login')
def articles_list_view(request):
    articles = Article.objects.all().order_by('-published_at')
    categories = ArticleCategory.objects.all()

    query = request.GET.get('q', '').strip()
    article_type = request.GET.get('type', '').strip()

    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(author_name__icontains=query))
    if article_type:
        articles = articles.filter(article_type=article_type)

    paginator = Paginator(articles, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'selected_type': article_type,
        'title': 'Articles & News Management | Admin Portal'
    }
    return render(request, 'admin_portal/articles_list.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def article_create_view(request):
    categories = ArticleCategory.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        author_name = request.POST.get('author_name', '').strip()
        author_title = request.POST.get('author_title', '').strip()
        category_id = request.POST.get('category')
        article_type = request.POST.get('article_type', 'scientific')
        excerpt = request.POST.get('excerpt', '').strip()
        content = request.POST.get('content', '').strip()
        reading_time = int(request.POST.get('reading_time', 5))
        is_featured = request.POST.get('is_featured') == '1'
        image_url_fallback = request.POST.get('image_url_fallback', '').strip()
        featured_image = request.FILES.get('featured_image')

        cat = get_object_or_404(ArticleCategory, id=category_id)
        article = Article.objects.create(
            title=title,
            author=request.user,
            author_name=author_name or request.user.display_name,
            author_title=author_title,
            category=cat,
            article_type=article_type,
            excerpt=excerpt,
            content=content,
            reading_time=reading_time,
            is_featured=is_featured,
            is_published=True,
            featured_image=featured_image,
            image_url_fallback=image_url_fallback
        )
        AdminActivityLog.objects.create(
            admin_user=request.user,
            action="Article Published",
            target_model="Article",
            target_id=str(article.id),
            details=f"Published article '{article.title[:50]}'"
        )
        messages.success(request, f"Article '{article.title}' published successfully.")
        return redirect('admin_portal:articles_list')

    return render(request, 'admin_portal/article_form.html', {'categories': categories, 'action': 'Create', 'title': 'Create New Article/News'})


@user_passes_test(staff_check, login_url='accounts:login')
def article_edit_view(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    categories = ArticleCategory.objects.all()

    if request.method == 'POST':
        article.title = request.POST.get('title', '').strip()
        article.author_name = request.POST.get('author_name', '').strip()
        article.author_title = request.POST.get('author_title', '').strip()
        cat_id = request.POST.get('category')
        if cat_id:
            article.category = get_object_or_404(ArticleCategory, id=cat_id)
        article.article_type = request.POST.get('article_type', 'scientific')
        article.excerpt = request.POST.get('excerpt', '').strip()
        article.content = request.POST.get('content', '').strip()
        article.reading_time = int(request.POST.get('reading_time', 5))
        article.is_featured = request.POST.get('is_featured') == '1'
        article.is_published = request.POST.get('is_published') == '1'
        article.image_url_fallback = request.POST.get('image_url_fallback', '').strip()
        if 'featured_image' in request.FILES:
            article.featured_image = request.FILES['featured_image']

        article.save()
        messages.success(request, f"Article '{article.title}' updated.")
        return redirect('admin_portal:articles_list')

    return render(request, 'admin_portal/article_form.html', {'article': article, 'categories': categories, 'action': 'Edit', 'title': 'Edit Article'})


@user_passes_test(staff_check, login_url='accounts:login')
def article_delete_view(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    title = article.title
    article.delete()
    messages.info(request, f"Article '{title}' deleted.")
    return redirect('admin_portal:articles_list')


# ==========================================
# EVENT MANAGEMENT
# ==========================================
@user_passes_test(staff_check, login_url='accounts:login')
def events_list_view(request):
    events = Event.objects.all().order_by('-start_date')
    paginator = Paginator(events, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'title': 'Event & Webinar Management | Admin Portal'
    }
    return render(request, 'admin_portal/events_list.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def event_create_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        event_type = request.POST.get('event_type', 'webinar')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        location = request.POST.get('location', '').strip()
        is_virtual = request.POST.get('is_virtual') == '1'
        virtual_meeting_url = request.POST.get('virtual_meeting_url', '').strip()
        description = request.POST.get('description', '').strip()
        schedule_details = request.POST.get('schedule_details', '').strip()
        keynote_speakers = request.POST.get('keynote_speakers', '').strip()
        max_attendees = int(request.POST.get('max_attendees', 500))
        banner_url_fallback = request.POST.get('banner_url_fallback', '').strip()
        banner_image = request.FILES.get('banner_image')

        event = Event.objects.create(
            title=title,
            event_type=event_type,
            start_date=start_date,
            end_date=end_date,
            location=location,
            is_virtual=is_virtual,
            virtual_meeting_url=virtual_meeting_url,
            description=description,
            schedule_details=schedule_details,
            keynote_speakers=keynote_speakers,
            max_attendees=max_attendees,
            banner_url_fallback=banner_url_fallback,
            banner_image=banner_image,
            status=Event.STATUS_UPCOMING
        )
        AdminActivityLog.objects.create(
            admin_user=request.user,
            action="Event Created",
            target_model="Event",
            target_id=str(event.id),
            details=f"Created event '{event.title}'"
        )
        messages.success(request, f"Event '{event.title}' created successfully.")
        return redirect('admin_portal:events_list')

    return render(request, 'admin_portal/event_form.html', {'action': 'Create', 'title': 'Create New Event'})


@user_passes_test(staff_check, login_url='accounts:login')
def event_registrations_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    registrations = event.registrations.all().order_by('-registered_at')

    context = {
        'event': event,
        'registrations': registrations,
        'title': f'Registrations: {event.title} | Admin Portal'
    }
    return render(request, 'admin_portal/event_registrations.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def event_delete_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    title = event.title
    event.delete()
    messages.info(request, f"Event '{title}' deleted.")
    return redirect('admin_portal:events_list')


# ==========================================
# CONTACT MESSAGES INBOX
# ==========================================
@user_passes_test(staff_check, login_url='accounts:login')
def contact_messages_view(request):
    messages_qs = ContactMessage.objects.all().order_by('-created_at')
    filter_status = request.GET.get('status', 'all')

    if filter_status == 'unread':
        messages_qs = messages_qs.filter(is_read=False)
    elif filter_status == 'read':
        messages_qs = messages_qs.filter(is_read=True)

    paginator = Paginator(messages_qs, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'filter_status': filter_status,
        'title': 'Contact Inquiries & Communications | Admin Portal'
    }
    return render(request, 'admin_portal/messages.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def message_mark_read_view(request, message_id):
    msg = get_object_or_404(ContactMessage, id=message_id)
    msg.is_read = not msg.is_read
    msg.save()
    messages.success(request, f"Message status toggled to {'Read' if msg.is_read else 'Unread'}.")
    return redirect('admin_portal:contact_messages')


@user_passes_test(staff_check, login_url='accounts:login')
def message_delete_view(request, message_id):
    msg = get_object_or_404(ContactMessage, id=message_id)
    msg.delete()
    messages.info(request, "Contact message deleted.")
    return redirect('admin_portal:contact_messages')


# ==========================================
# ANNOUNCEMENTS & WEBSITE CONFIG
# ==========================================
@user_passes_test(staff_check, login_url='accounts:login')
def announcements_view(request):
    announcements = Announcement.objects.all().order_by('-created_at')
    config = PortalSystemConfig.objects.first()
    if not config:
        config = PortalSystemConfig.objects.create()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create_announcement':
            title = request.POST.get('title', '').strip()
            content = request.POST.get('content', '').strip()
            style = request.POST.get('alert_style', 'info')
            link = request.POST.get('link_url', '').strip()
            link_text = request.POST.get('link_text', 'Read Dispatch').strip()
            Announcement.objects.create(
                title=title,
                content=content,
                alert_style=style,
                link_url=link,
                link_text=link_text,
                is_active=True
            )
            messages.success(request, "Scientific announcement published sitewide.")
        elif action == 'update_settings':
            config.site_name = request.POST.get('site_name', config.site_name).strip()
            config.contact_email = request.POST.get('contact_email', config.contact_email).strip()
            config.contact_phone = request.POST.get('contact_phone', config.contact_phone).strip()
            config.address = request.POST.get('address', config.address).strip()
            config.hero_headline = request.POST.get('hero_headline', config.hero_headline).strip()
            config.hero_subheadline = request.POST.get('hero_subheadline', config.hero_subheadline).strip()
            config.save()
            messages.success(request, "Portal system settings updated successfully.")
        return redirect('admin_portal:announcements')

    context = {
        'announcements': announcements,
        'config': config,
        'title': 'Announcements & Portal Settings | Admin Portal'
    }
    return render(request, 'admin_portal/announcements.html', context)


@user_passes_test(staff_check, login_url='accounts:login')
def toggle_announcement_view(request, announcement_id):
    ann = get_object_or_404(Announcement, id=announcement_id)
    ann.is_active = not ann.is_active
    ann.save()
    messages.info(request, f"Announcement '{ann.title[:30]}' status toggled.")
    return redirect('admin_portal:announcements')


@user_passes_test(staff_check, login_url='accounts:login')
def delete_announcement_view(request, announcement_id):
    ann = get_object_or_404(Announcement, id=announcement_id)
    ann.delete()
    messages.info(request, "Announcement removed.")
    return redirect('admin_portal:announcements')

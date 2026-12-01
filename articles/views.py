from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.contrib import messages
from .models import Article, ArticleCategory, ArticleBookmark


def article_list_view(request):
    """List of scientific articles, news dispatches, expedition reports, and climate updates."""
    article_type = request.GET.get('type', '').strip()
    category_slug = request.GET.get('category', '').strip()
    query = request.GET.get('q', '').strip()

    articles = Article.objects.filter(is_published=True)

    if article_type:
        articles = articles.filter(article_type=article_type)

    if category_slug:
        articles = articles.filter(category__slug=category_slug)

    if query:
        articles = articles.filter(
            Q(title__icontains=query) |
            Q(excerpt__icontains=query) |
            Q(content__icontains=query) |
            Q(author_name__icontains=query)
        )

    categories = ArticleCategory.objects.all()

    # Pagination
    paginator = Paginator(articles, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Bookmarked IDs
    bookmarked_ids = set()
    if request.user.is_authenticated:
        bookmarked_ids = set(request.user.article_bookmarks.values_list('article_id', flat=True))

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_type': article_type,
        'selected_category': category_slug,
        'query': query,
        'bookmarked_ids': bookmarked_ids,
        'total_count': paginator.count,
        'title': 'Polar Science Articles & Climate Dispatches'
    }
    return render(request, 'articles/list.html', context)


def article_detail_view(request, slug):
    """Detailed article view with related posts, social sharing, and bookmarks."""
    article = get_object_or_404(Article, slug=slug, is_published=True)
    
    # Increment view counter
    Article.objects.filter(pk=article.pk).update(views_count=article.views_count + 1)
    article.refresh_from_db(fields=['views_count'])

    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = ArticleBookmark.objects.filter(user=request.user, article=article).exists()

    related_articles = Article.objects.filter(
        category=article.category,
        is_published=True
    ).exclude(pk=article.pk)[:3]

    context = {
        'article': article,
        'is_bookmarked': is_bookmarked,
        'related_articles': related_articles,
        'title': f'{article.title} | Polar Science Portal'
    }
    return render(request, 'articles/detail.html', context)


@login_required
def toggle_article_bookmark_view(request, slug):
    """Toggles bookmarking for scientific articles."""
    article = get_object_or_404(Article, slug=slug, is_published=True)
    bookmark, created = ArticleBookmark.objects.get_or_create(user=request.user, article=article)

    if not created:
        bookmark.delete()
        bookmarked = False
        messages.info(request, f'Removed "{article.title[:40]}..." from your bookmarks.')
    else:
        bookmarked = True
        messages.success(request, f'Bookmarked "{article.title[:40]}..." successfully.')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'bookmarked': bookmarked,
            'message': 'Bookmark updated.'
        })

    return redirect(request.META.get('HTTP_REFERER', 'articles:article_detail', slug=slug))

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import MediaItem, MediaCategory


def media_list_view(request):
    """Media gallery view for expedition photos, research videos, and scientific infographics."""
    media_type = request.GET.get('type', '').strip()
    category_slug = request.GET.get('category', '').strip()
    query = request.GET.get('q', '').strip()

    items = MediaItem.objects.all()

    if media_type:
        items = items.filter(media_type=media_type)

    if category_slug:
        items = items.filter(category__slug=category_slug)

    if query:
        items = items.filter(
            Q(title__icontains=query) |
            Q(caption__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query) |
            Q(expedition_name__icontains=query)
        )

    categories = MediaCategory.objects.all()

    # Pagination
    paginator = Paginator(items, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_type': media_type,
        'selected_category': category_slug,
        'query': query,
        'total_count': paginator.count,
        'title': 'Polar Media & Expedition Gallery'
    }
    return render(request, 'media_gallery/list.html', context)


def media_detail_view(request, slug):
    """Detailed view for a single media item."""
    item = get_object_or_404(MediaItem, slug=slug)
    MediaItem.objects.filter(pk=item.pk).update(views_count=item.views_count + 1)
    item.refresh_from_db(fields=['views_count'])

    related_items = MediaItem.objects.filter(category=item.category).exclude(pk=item.pk)[:4]

    context = {
        'item': item,
        'related_items': related_items,
        'title': f'{item.title} | Polar Media Gallery'
    }
    return render(request, 'media_gallery/detail.html', context)

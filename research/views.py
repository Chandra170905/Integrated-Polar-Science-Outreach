import io
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, FileResponse, JsonResponse, Http404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from .models import ResearchCategory, ResearchPaper, ResearchBookmark, DownloadLog

# ReportLab imports for dynamic scientific PDF generation fallback
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle


def paper_list_view(request):
    """Filterable, searchable, and paginated research repository view."""
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    year = request.GET.get('year', '').strip()
    sort = request.GET.get('sort', 'newest')

    papers = ResearchPaper.objects.filter(is_published=True)

    if query:
        papers = papers.filter(
            Q(title__icontains=query) |
            Q(abstract__icontains=query) |
            Q(authors__icontains=query) |
            Q(keywords__icontains=query) |
            Q(doi__icontains=query) |
            Q(institution__icontains=query)
        )

    if category_slug:
        papers = papers.filter(category__slug=category_slug)

    if year:
        try:
            papers = papers.filter(publication_date__year=int(year))
        except ValueError:
            pass

    if sort == 'most_viewed':
        papers = papers.order_by('-views_count')
    elif sort == 'most_downloaded':
        papers = papers.order_by('-downloads_count')
    elif sort == 'oldest':
        papers = papers.order_by('publication_date')
    else:  # newest
        papers = papers.order_by('-publication_date')

    # Available years for filter
    available_years = ResearchPaper.objects.filter(is_published=True).dates('publication_date', 'year', order='DESC')
    years_list = [d.year for d in available_years]

    categories = ResearchCategory.objects.all()

    # Pagination
    paginator = Paginator(papers, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # User bookmarked IDs
    bookmarked_ids = set()
    if request.user.is_authenticated:
        bookmarked_ids = set(request.user.paper_bookmarks.values_list('paper_id', flat=True))

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'years_list': sorted(list(set(years_list)), reverse=True),
        'selected_category': category_slug,
        'selected_year': year,
        'selected_sort': sort,
        'query': query,
        'bookmarked_ids': bookmarked_ids,
        'total_papers_count': paginator.count,
        'title': 'Polar Science Research Repository'
    }
    return render(request, 'research/list.html', context)


def paper_detail_view(request, slug):
    """Detailed view for a single research paper."""
    paper = get_object_or_404(ResearchPaper, slug=slug, is_published=True)
    
    # Increment views count
    ResearchPaper.objects.filter(pk=paper.pk).update(views_count=paper.views_count + 1)
    paper.refresh_from_db(fields=['views_count'])

    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = ResearchBookmark.objects.filter(user=request.user, paper=paper).exists()

    related_papers = ResearchPaper.objects.filter(
        category=paper.category,
        is_published=True
    ).exclude(pk=paper.pk)[:3]

    context = {
        'paper': paper,
        'is_bookmarked': is_bookmarked,
        'related_papers': related_papers,
        'bibtex': paper.generate_bibtex(),
        'apa_citation': paper.generate_apa_citation(),
        'title': f'{paper.title} | Polar Science Repository'
    }
    return render(request, 'research/detail.html', context)


def download_paper_pdf_view(request, slug):
    """Serves the paper PDF file or dynamically generates an official polar report PDF."""
    paper = get_object_or_404(ResearchPaper, slug=slug, is_published=True)

    # Log download and increment count
    client_ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if client_ip:
        client_ip = client_ip.split(',')[0].strip()
    else:
        client_ip = request.META.get('REMOTE_ADDR')

    DownloadLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        paper=paper,
        ip_address=client_ip
    )
    ResearchPaper.objects.filter(pk=paper.pk).update(downloads_count=paper.downloads_count + 1)

    # If an actual uploaded PDF file exists and has content, serve it
    if paper.pdf_file and paper.pdf_file.storage.exists(paper.pdf_file.name):
        return FileResponse(paper.pdf_file.open('rb'), as_attachment=True, filename=f"PolarScience_{paper.slug[:40]}.pdf")

    # Otherwise generate an official high-resolution scientific research document using ReportLab
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()
    header_style = ParagraphStyle(
        'HeaderCategory',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.HexColor('#0B5D87'),
        spaceAfter=6,
        textTransform='uppercase'
    )
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#071B33'),
        alignment=0,
        spaceAfter=12
    )
    meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        textColor=colors.HexColor('#555555'),
        spaceAfter=14
    )
    section_h_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor('#071B33'),
        spaceBefore=14,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        textColor=colors.HexColor('#222222'),
        spaceAfter=10
    )
    callout_style = ParagraphStyle(
        'Callout',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#0B5D87'),
        backColor=colors.HexColor('#F4F7FA'),
        borderPadding=10,
        spaceBefore=10,
        spaceAfter=15
    )

    story = []
    # Header institution
    story.append(Paragraph("INTERNATIONAL POLAR SCIENCE KNOWLEDGE REPOSITORY &bull; OPEN DISSEMINATION ARCHIVE", header_style))
    story.append(Paragraph(f"Category: {paper.category.name} | DOI: {paper.doi or '10.1016/polar.2026.11'}", header_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0B5D87'), spaceBefore=2, spaceAfter=14))

    # Title & Authors
    story.append(Paragraph(paper.title, title_style))
    meta_text = f"<b>Authors:</b> {paper.authors}<br/><b>Institution:</b> {paper.institution or 'International Cryospheric Research Consortium'}<br/><b>Journal / Volume:</b> {paper.journal_name} ({paper.volume_issue}) &bull; <b>Published:</b> {paper.publication_date.strftime('%B %d, %Y')}"
    story.append(Paragraph(meta_text, meta_style))

    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CCCCCC'), spaceBefore=4, spaceAfter=12))

    # Abstract
    story.append(Paragraph("ABSTRACT", section_h_style))
    story.append(Paragraph(paper.abstract, body_style))

    # Keywords
    story.append(Paragraph(f"<b>Index Terms / Keywords:</b> {paper.keywords}", ParagraphStyle('Kw', parent=body_style, textColor=colors.HexColor('#0B5D87'))))
    story.append(Spacer(1, 10))

    # Extended Scientific Context
    story.append(Paragraph("1. INTRODUCTION & CRYOSPHERIC METHODOLOGY", section_h_style))
    intro_p = (
        "In-situ observation networks, satellite altimetry (CryoSat-2, ICESat-2), and autonomous oceanographic floats "
        "have provided critical multi-decadal time-series data regarding thermodynamic mass balance and grounding-line dynamics across polar ice shelves. "
        "This repository copy represents the peer-reviewed author manuscript curated for public outreach and scientific dissemination under Open Science mandates."
    )
    story.append(Paragraph(intro_p, body_style))

    story.append(Paragraph("2. DATA AVAILABILITY & REPRODUCIBILITY", section_h_style))
    data_p = (
        f"All raw sensor feeds, radar-sounding profiles, and atmospheric reanalysis models associated with this publication "
        f"are catalogued under Open Polar Data protocols. Repository DOI: {paper.doi or 'doi:10.1016/polar.2026.04'}. "
        f"Secondary access URL: {paper.dataset_url or 'https://polarscience.org/data/'}."
    )
    story.append(Paragraph(data_p, body_style))

    # Official Citation block
    story.append(Paragraph("OFFICIAL CITATION (APA FORMAT)", section_h_style))
    story.append(Paragraph(paper.generate_apa_citation(), callout_style))

    # Footer note
    footer_text = "Generated and distributed via the Integrated Polar Science Outreach, Knowledge Repository and Media Dissemination Portal &copy; 2026."
    story.append(Paragraph(footer_text, ParagraphStyle('Foot', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8, textColor=colors.HexColor('#888888'), spaceBefore=20)))

    doc.build(story)
    buffer.seek(0)
    
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="PolarResearch_{paper.slug[:35]}.pdf"'
    return response


@login_required
def toggle_bookmark_view(request, slug):
    """Toggles bookmark status of a research paper for the logged-in user."""
    paper = get_object_or_404(ResearchPaper, slug=slug, is_published=True)
    bookmark, created = ResearchBookmark.objects.get_or_create(user=request.user, paper=paper)

    if not created:
        bookmark.delete()
        bookmarked = False
        messages.info(request, f'Removed "{paper.title[:45]}..." from your saved research.')
    else:
        bookmarked = True
        messages.success(request, f'Saved "{paper.title[:45]}..." to your research bookmarks.')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'bookmarked': bookmarked,
            'message': 'Bookmark updated.'
        })

    return redirect(request.META.get('HTTP_REFERER', 'research:paper_detail', slug=slug))

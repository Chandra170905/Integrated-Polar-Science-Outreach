import io
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, FileResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from .models import EducationalResource, Quiz, QuizQuestion, QuizOption, QuizAttempt

# ReportLab for dynamic educational study sheet PDF download
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable


def education_list_view(request):
    """Educational materials, curriculum guides, worksheets, and interactive polar science quizzes."""
    resource_type = request.GET.get('type', '').strip()
    audience = request.GET.get('audience', '').strip()
    query = request.GET.get('q', '').strip()

    resources = EducationalResource.objects.all()

    if resource_type:
        resources = resources.filter(resource_type=resource_type)

    if audience:
        resources = resources.filter(target_audience=audience)

    if query:
        resources = resources.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(subject_area__icontains=query) |
            Q(learning_outcomes__icontains=query)
        )

    quizzes = Quiz.objects.filter(is_active=True)

    paginator = Paginator(resources, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'quizzes': quizzes,
        'selected_type': resource_type,
        'selected_audience': audience,
        'query': query,
        'total_count': paginator.count,
        'title': 'Polar Science Outreach & Educational Resources'
    }
    return render(request, 'education/list.html', context)


def download_resource_view(request, slug):
    """Serves the educational file or dynamically builds an official curriculum worksheet PDF."""
    resource = get_object_or_404(EducationalResource, slug=slug)
    EducationalResource.objects.filter(pk=resource.pk).update(downloads_count=resource.downloads_count + 1)

    if resource.file and resource.file.storage.exists(resource.file.name):
        return FileResponse(resource.file.open('rb'), as_attachment=True, filename=f"PolarEducation_{resource.slug[:35]}.pdf")

    # Generate an official educational worksheet PDF using ReportLab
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
        'EduHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.HexColor('#0B5D87'),
        spaceAfter=4,
        textTransform='uppercase'
    )
    title_style = ParagraphStyle(
        'EduTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#071B33'),
        alignment=0,
        spaceAfter=10
    )
    section_h = ParagraphStyle(
        'EduSec',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor('#071B33'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'EduBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        textColor=colors.HexColor('#222222'),
        spaceAfter=10
    )

    story = []
    story.append(Paragraph("POLAR SCIENCE OUTREACH & EDUCATION PROGRAM", header_style))
    story.append(Paragraph(f"Type: {resource.get_resource_type_display()} | Target: {resource.get_target_audience_display()}", header_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#24C6DC'), spaceBefore=2, spaceAfter=14))

    story.append(Paragraph(resource.title, title_style))
    story.append(Paragraph(f"<b>Subject Focus:</b> {resource.subject_area}", body_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("OVERVIEW & OBJECTIVES", section_h))
    story.append(Paragraph(resource.description, body_style))

    if resource.learning_outcomes:
        story.append(Paragraph("KEY LEARNING OUTCOMES", section_h))
        story.append(Paragraph(resource.learning_outcomes, body_style))

    story.append(Paragraph("STUDY & REFLECTION QUESTIONS", section_h))
    questions = [
        "1. How do changes in Antarctic ice sheet mass balance affect sea-level rise and thermohaline ocean circulation?",
        "2. Compare the seasonal dynamics of Arctic multi-year sea ice with Antarctic peripheral pack ice.",
        "3. Describe three critical adaptations of polar extremophiles inhabiting subglacial lakes or permafrost cores."
    ]
    for q in questions:
        story.append(Paragraph(q, body_style))

    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#CCCCCC'), spaceBefore=15, spaceAfter=10))
    story.append(Paragraph("Distributed by the Integrated Polar Science Outreach, Knowledge Repository and Media Dissemination Portal &copy; 2026. Free for educational non-commercial use.", ParagraphStyle('Foot', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#777777'))))

    doc.build(story)
    buffer.seek(0)

    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="PolarEdu_{resource.slug[:35]}.pdf"'
    return response


def quiz_detail_view(request, slug):
    """Interactive quiz presentation and submission handling with instant scientific grading."""
    quiz = get_object_or_404(Quiz, slug=slug, is_active=True)
    questions = quiz.questions.prefetch_related('options').all()

    result_data = None

    if request.method == 'POST':
        correct_count = 0
        total_questions = questions.count()
        question_breakdown = []

        for q in questions:
            selected_option_id = request.POST.get(f'question_{q.id}')
            correct_option = q.options.filter(is_correct=True).first()
            user_option = None
            is_user_correct = False

            if selected_option_id:
                try:
                    user_option = QuizOption.objects.get(id=int(selected_option_id), question=q)
                    if user_option.is_correct:
                        correct_count += 1
                        is_user_correct = True
                except (ValueError, QuizOption.DoesNotExist):
                    pass

            question_breakdown.append({
                'question': q,
                'user_option': user_option,
                'correct_option': correct_option,
                'is_correct': is_user_correct,
                'explanation': q.explanation
            })

        percentage = round((correct_count / total_questions * 100), 1) if total_questions > 0 else 0
        passed = percentage >= 60.0

        # Save attempt
        attempt = QuizAttempt.objects.create(
            user=request.user if request.user.is_authenticated else None,
            quiz=quiz,
            score=correct_count,
            total_questions=total_questions,
            percentage=percentage,
            passed=passed
        )

        result_data = {
            'score': correct_count,
            'total': total_questions,
            'percentage': percentage,
            'passed': passed,
            'breakdown': question_breakdown,
            'attempt': attempt
        }

    context = {
        'quiz': quiz,
        'questions': questions,
        'result_data': result_data,
        'title': f'{quiz.title} | Interactive Polar Science Quiz'
    }
    return render(request, 'education/quiz_detail.html', context)

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import ContactMessage


def contact_view(request):
    """Contact page with form submission stored in the database."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        organization = request.POST.get('organization', '').strip()
        department = request.POST.get('department', 'general').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if not name or not email or not subject or not message:
            messages.error(request, "Please fill in all required fields (Name, Email, Subject, and Message).")
            return render(request, 'contact/contact.html', {'title': 'Contact Polar Science Consortium'})

        ContactMessage.objects.create(
            name=name,
            email=email,
            organization=organization,
            department=department,
            subject=subject,
            message=message
        )

        messages.success(request, f"Thank you, {name}! Your message has been routed to the {department.title()} division. Our secretariat will respond shortly.")
        return redirect('contact:contact')

    return render(request, 'contact/contact.html', {'title': 'Contact Polar Science Consortium & Dissemination Portal'})

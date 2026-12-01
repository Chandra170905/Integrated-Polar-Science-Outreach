from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Event, EventRegistration
from user_portal.models import Notification


def event_list_view(request):
    """List of upcoming and archived polar conferences, webinars, and field briefings."""
    status = request.GET.get('status', 'upcoming').strip()
    event_type = request.GET.get('type', '').strip()
    query = request.GET.get('q', '').strip()

    events = Event.objects.all()

    if status == 'upcoming':
        events = events.filter(status=Event.STATUS_UPCOMING)
    elif status == 'completed':
        events = events.filter(status=Event.STATUS_COMPLETED)

    if event_type:
        events = events.filter(event_type=event_type)

    if query:
        events = events.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query) |
            Q(keynote_speakers__icontains=query)
        )

    paginator = Paginator(events, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    registered_event_ids = set()
    if request.user.is_authenticated:
        registered_event_ids = set(
            EventRegistration.objects.filter(
                Q(user=request.user) | Q(email__iexact=request.user.email),
                status=EventRegistration.STATUS_CONFIRMED
            ).values_list('event_id', flat=True)
        )

    context = {
        'page_obj': page_obj,
        'selected_status': status,
        'selected_type': event_type,
        'query': query,
        'registered_event_ids': registered_event_ids,
        'total_count': paginator.count,
        'title': 'Polar Science Conferences, Webinars & Symposia'
    }
    return render(request, 'events/list.html', context)


def event_detail_view(request, slug):
    """Detailed agenda, keynote speakers, and registration for an event."""
    event = get_object_or_404(Event, slug=slug)

    is_registered = False
    existing_registration = None

    if request.user.is_authenticated:
        existing_registration = EventRegistration.objects.filter(
            Q(user=request.user) | Q(email__iexact=request.user.email),
            event=event,
            status=EventRegistration.STATUS_CONFIRMED
        ).first()
        is_registered = existing_registration is not None

    context = {
        'event': event,
        'is_registered': is_registered,
        'registration': existing_registration,
        'title': f'{event.title} | Polar Science Events'
    }
    return render(request, 'events/detail.html', context)


def event_register_view(request, slug):
    """Processes working event registration for authenticated users or public attendees."""
    event = get_object_or_404(Event, slug=slug)

    if request.method == 'POST':
        if event.is_full:
            messages.error(request, "This polar session has reached maximum capacity.")
            return redirect('events:event_detail', slug=slug)

        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        institution = request.POST.get('institution', '').strip()
        attendance_mode = request.POST.get('attendance_mode', 'Virtual Online').strip()
        notes = request.POST.get('dietary_or_accessibility_notes', '').strip()

        # If user is authenticated, fill in default details if blank
        if request.user.is_authenticated:
            if not full_name:
                full_name = request.user.display_name
            if not email:
                email = request.user.email
            if not institution and request.user.institution:
                institution = request.user.institution

        if not full_name or not email:
            messages.error(request, "Full name and a valid institutional or personal email are required.")
            return redirect('events:event_detail', slug=slug)

        # Check existing registration
        existing = EventRegistration.objects.filter(event=event, email__iexact=email).first()
        if existing:
            if existing.status == EventRegistration.STATUS_CONFIRMED:
                messages.warning(request, f"You are already registered for this event! Your ticket code is {existing.ticket_code}.")
                return redirect('events:event_detail', slug=slug)
            else:
                # Reactivate registration
                existing.status = EventRegistration.STATUS_CONFIRMED
                existing.save()
                messages.success(request, f"Your registration has been reactivated. Ticket: {existing.ticket_code}")
                return redirect('events:event_detail', slug=slug)

        # Create new confirmed registration
        registration = EventRegistration.objects.create(
            event=event,
            user=request.user if request.user.is_authenticated else None,
            full_name=full_name,
            email=email,
            institution=institution,
            attendance_mode=attendance_mode,
            dietary_or_accessibility_notes=notes,
            status=EventRegistration.STATUS_CONFIRMED
        )

        # If authenticated, create a user portal notification
        if request.user.is_authenticated:
            Notification.objects.create(
                user=request.user,
                title=f"Event Confirmed: {event.title[:35]}",
                message=f"You have successfully registered for {event.title}. Your pass code is {registration.ticket_code}.",
                link_url=f"/events/{event.slug}/",
                icon="bi-calendar-check-fill"
            )

        messages.success(request, f"Registration confirmed! Your Pass/Ticket code is: {registration.ticket_code}. Save this for entry.")
        return redirect('events:event_detail', slug=slug)

    return redirect('events:event_detail', slug=slug)

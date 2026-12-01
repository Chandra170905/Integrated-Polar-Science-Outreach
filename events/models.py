from django.db import models
from django.conf import settings
from django.utils.text import slugify
import uuid


class Event(models.Model):
    TYPE_WEBINAR = 'webinar'
    TYPE_CONFERENCE = 'conference'
    TYPE_WORKSHOP = 'workshop'
    TYPE_SYMPOSIUM = 'symposium'
    TYPE_BRIEFING = 'briefing'

    TYPE_CHOICES = [
        (TYPE_WEBINAR, 'Virtual Scientific Webinar'),
        (TYPE_CONFERENCE, 'International Polar Conference'),
        (TYPE_WORKSHOP, 'Technical Workshop & Data Training'),
        (TYPE_SYMPOSIUM, 'Polar Climate Symposium'),
        (TYPE_BRIEFING, 'Expedition Field Briefing'),
    ]

    STATUS_UPCOMING = 'upcoming'
    STATUS_ONGOING = 'ongoing'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_UPCOMING, 'Upcoming'),
        (STATUS_ONGOING, 'Live / In-Session'),
        (STATUS_COMPLETED, 'Concluded & Archived'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    event_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default=TYPE_WEBINAR)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_UPCOMING)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    time_zone = models.CharField(max_length=50, default="UTC / GMT")
    location = models.CharField(max_length=250, default="Virtual Platform / Global Broadcast")
    is_virtual = models.BooleanField(default=True)
    virtual_meeting_url = models.URLField(blank=True, help_text="Stream / Meeting link for registered attendees")
    banner_image = models.ImageField(upload_to='events/%Y/', blank=True, null=True)
    banner_url_fallback = models.URLField(blank=True, help_text="Direct image fallback URL")
    description = models.TextField()
    schedule_details = models.TextField(blank=True, help_text="Agenda / timeline breakdown")
    keynote_speakers = models.TextField(blank=True, help_text="Featured scientists & presenters")
    max_attendees = models.PositiveIntegerField(default=500, help_text="Capacity limit (0 for unlimited)")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_date']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:250]
            candidate = base_slug
            idx = 1
            while Event.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{idx}"
                idx += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.start_date.strftime('%b %d, %Y')})"

    @property
    def display_banner(self):
        if self.banner_image:
            return self.banner_image.url
        if self.banner_url_fallback:
            return self.banner_url_fallback
        return "https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?auto=format&fit=crop&w=1200&q=80"

    @property
    def registered_count(self):
        return self.registrations.filter(status='confirmed').count()

    @property
    def is_full(self):
        if self.max_attendees <= 0:
            return False
        return self.registered_count >= self.max_attendees


class EventRegistration(models.Model):
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_CONFIRMED, 'Confirmed Registration'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="event_registrations")
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    institution = models.CharField(max_length=250, blank=True)
    ticket_code = models.CharField(max_length=50, unique=True, editable=False)
    attendance_mode = models.CharField(max_length=50, default="Virtual Online", blank=True)
    dietary_or_accessibility_notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registered_at']
        unique_together = ('event', 'email')

    def save(self, *args, **kwargs):
        if not self.ticket_code:
            self.ticket_code = f"POLAR-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_code} - {self.full_name} ({self.event.title[:30]})"

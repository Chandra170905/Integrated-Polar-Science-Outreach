from django.db import models


class Announcement(models.Model):
    STYLE_INFO = 'info'
    STYLE_WARNING = 'warning'
    STYLE_SUCCESS = 'success'
    STYLE_PRIMARY = 'primary'
    STYLE_DANGER = 'danger'

    STYLE_CHOICES = [
        (STYLE_INFO, 'Information (Cyan/Blue)'),
        (STYLE_WARNING, 'Advisory (Amber)'),
        (STYLE_SUCCESS, 'Scientific Milestone (Green)'),
        (STYLE_PRIMARY, 'Urgent Expedition Alert (Deep Blue)'),
        (STYLE_DANGER, 'Climate Critical Alert (Red)'),
    ]

    title = models.CharField(max_length=255)
    content = models.TextField()
    alert_style = models.CharField(max_length=20, choices=STYLE_CHOICES, default=STYLE_INFO)
    link_url = models.CharField(max_length=300, blank=True, help_text="Optional target link URL")
    link_text = models.CharField(max_length=100, default="Read Dispatch", blank=True)
    is_active = models.BooleanField(default=True)
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class PolarMetric(models.Model):
    key = models.SlugField(max_length=100, unique=True)
    label = models.CharField(max_length=150)
    value = models.CharField(max_length=50, help_text="e.g. 48, 1840, 32.6, 99.4")
    prefix = models.CharField(max_length=10, blank=True)
    suffix = models.CharField(max_length=20, blank=True, help_text="e.g. +, TB, %, Stations")
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=80, default="bi-snow", help_text="Bootstrap or FontAwesome icon class")
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self):
        return f"{self.label}: {self.prefix}{self.value}{self.suffix}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    interest_area = models.CharField(max_length=100, default='all', blank=True)
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email

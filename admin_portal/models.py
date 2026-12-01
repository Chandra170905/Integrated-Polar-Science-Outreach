from django.db import models
from django.conf import settings


class AdminActivityLog(models.Model):
    admin_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="admin_actions")
    action = models.CharField(max_length=150)
    target_model = models.CharField(max_length=100)
    target_id = models.CharField(max_length=100, blank=True)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M')} - {self.admin_user}: {self.action}"


class PortalSystemConfig(models.Model):
    site_name = models.CharField(max_length=200, default="Integrated Polar Science Outreach & Knowledge Repository")
    contact_email = models.EmailField(default="outreach@polarscience.org")
    contact_phone = models.CharField(max_length=50, default="+1 (800) 412-POLAR")
    address = models.CharField(max_length=300, default="International Cryosphere & Polar Science Consortium, McMurdo / Cambridge / Geneva")
    active_maintenance = models.BooleanField(default=False)
    allow_public_registrations = models.BooleanField(default=True)
    hero_headline = models.CharField(max_length=255, default="Discover the Science of Our Polar World")
    hero_subheadline = models.TextField(default="Bridging international Arctic and Antarctic research, cryospheric monitoring, scientific publications, and global education outreach.")

    def __str__(self):
        return self.site_name

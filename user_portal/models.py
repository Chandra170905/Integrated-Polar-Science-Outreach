from django.db import models
from django.conf import settings


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="portal_notifications")
    title = models.CharField(max_length=200)
    message = models.TextField()
    link_url = models.CharField(max_length=300, blank=True)
    icon = models.CharField(max_length=80, default="bi-bell-fill")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"

from django.db import models


class ContactMessage(models.Model):
    DEPT_GENERAL = 'general'
    DEPT_COLLABORATION = 'collaboration'
    DEPT_MEDIA = 'media'
    DEPT_EDUCATION = 'education'
    DEPT_TECH = 'tech'

    DEPT_CHOICES = [
        (DEPT_GENERAL, 'General Inquiry'),
        (DEPT_COLLABORATION, 'Scientific Research Collaboration'),
        (DEPT_MEDIA, 'Media & Press Dissemination'),
        (DEPT_EDUCATION, 'Educational Outreach Program'),
        (DEPT_TECH, 'Data Access & Technical Support'),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    organization = models.CharField(max_length=250, blank=True)
    department = models.CharField(max_length=30, choices=DEPT_CHOICES, default=DEPT_GENERAL)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    replied = models.BooleanField(default=False)
    admin_notes = models.TextField(blank=True, help_text="Internal notes or response record")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_department_display()}] {self.subject} from {self.name}"

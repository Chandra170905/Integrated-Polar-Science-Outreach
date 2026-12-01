from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_STUDENT = 'student'
    ROLE_RESEARCHER = 'researcher'
    ROLE_EDUCATOR = 'educator'
    ROLE_GENERAL = 'general'

    ROLE_CHOICES = [
        (ROLE_STUDENT, 'Student / Scholar'),
        (ROLE_RESEARCHER, 'Polar Scientist / Researcher'),
        (ROLE_EDUCATOR, 'Educator / Professor'),
        (ROLE_GENERAL, 'General Enthusiast / Public'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_GENERAL,
        help_text="Primary persona on the Polar Science Portal"
    )
    institution = models.CharField(max_length=255, blank=True, help_text="University, Research Institute, or Organization")
    department = models.CharField(max_length=255, blank=True)
    country = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True, max_length=1500)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    orcid_id = models.CharField(max_length=50, blank=True, verbose_name="ORCID iD")
    website = models.URLField(blank=True)
    is_verified_researcher = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def display_name(self):
        return self.get_full_name() if (self.first_name or self.last_name) else self.username

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return f"https://ui-avatars.com/api/?name={self.first_name}+{self.last_name}&background=0B5D87&color=fff&size=160"

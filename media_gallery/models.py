from django.db import models
from django.utils.text import slugify


class MediaCategory(models.Model):
    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Media Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class MediaItem(models.Model):
    TYPE_IMAGE = 'image'
    TYPE_VIDEO = 'video'
    TYPE_INFOGRAPHIC = 'infographic'

    TYPE_CHOICES = [
        (TYPE_IMAGE, 'Expedition Photograph'),
        (TYPE_VIDEO, 'Scientific Video / Documentary'),
        (TYPE_INFOGRAPHIC, 'Scientific Infographic'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    media_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_IMAGE)
    category = models.ForeignKey(MediaCategory, on_delete=models.CASCADE, related_name="media_items")
    image_file = models.ImageField(upload_to='media_gallery/%Y/%m/', blank=True, null=True)
    media_url_fallback = models.URLField(blank=True, help_text="Direct image URL or YouTube/Vimeo embed URL")
    caption = models.CharField(max_length=350, blank=True)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True, help_text="e.g. Weddell Sea, Svalbard, McMurdo Sound")
    expedition_name = models.CharField(max_length=200, blank=True, help_text="e.g. Amundsen-Bellingshausen Ice Drift 2025")
    photographer = models.CharField(max_length=200, blank=True, default="Polar Science Consortium")
    date_taken = models.DateField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:250]
            candidate = base_slug
            idx = 1
            while MediaItem.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{idx}"
                idx += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_media_type_display()}] {self.title}"

    @property
    def display_url(self):
        if self.image_file:
            return self.image_file.url
        if self.media_url_fallback:
            return self.media_url_fallback
        return "https://images.unsplash.com/photo-1517411032315-54ef2cb783bb?auto=format&fit=crop&w=1200&q=80"

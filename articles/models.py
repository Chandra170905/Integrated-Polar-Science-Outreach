from django.db import models
from django.conf import settings
from django.utils.text import slugify


class ArticleCategory(models.Model):
    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    description = models.TextField(blank=True)
    badge_color = models.CharField(max_length=30, default="info")

    class Meta:
        verbose_name_plural = "Article Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Article(models.Model):
    TYPE_SCIENTIFIC = 'scientific'
    TYPE_NEWS = 'news'
    TYPE_EXPEDITION = 'expedition'
    TYPE_CLIMATE = 'climate'

    TYPE_CHOICES = [
        (TYPE_SCIENTIFIC, 'Scientific Article'),
        (TYPE_NEWS, 'Polar Science News'),
        (TYPE_EXPEDITION, 'Expedition Dispatch'),
        (TYPE_CLIMATE, 'Climate Alert & Analysis'),
    ]

    title = models.CharField(max_length=300)
    slug = models.SlugField(max_length=320, unique=True, blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="articles")
    author_name = models.CharField(max_length=200, help_text="Byline displayed publicly")
    author_title = models.CharField(max_length=200, blank=True, help_text="e.g. Senior Glaciologist, British Antarctic Survey")
    category = models.ForeignKey(ArticleCategory, on_delete=models.CASCADE, related_name="articles")
    article_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default=TYPE_SCIENTIFIC)
    featured_image = models.ImageField(upload_to='articles/%Y/%m/', blank=True, null=True)
    image_caption = models.CharField(max_length=300, blank=True)
    image_url_fallback = models.URLField(blank=True, help_text="Direct image URL if file not uploaded")
    excerpt = models.TextField(help_text="Short summary for cards and search snippets")
    content = models.TextField(help_text="Full article text or formatted HTML")
    reading_time = models.PositiveIntegerField(default=5, help_text="Estimated reading time in minutes")
    
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    views_count = models.PositiveIntegerField(default=0)
    published_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:280]
            candidate = base_slug
            idx = 1
            while Article.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{idx}"
                idx += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def display_image(self):
        if self.featured_image:
            return self.featured_image.url
        if self.image_url_fallback:
            return self.image_url_fallback
        return "https://images.unsplash.com/photo-1517411032315-54ef2cb783bb?auto=format&fit=crop&w=1200&q=80"


class ArticleBookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="article_bookmarks")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'article')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.article.title[:40]}"

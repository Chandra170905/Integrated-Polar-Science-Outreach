from django.db import models
from django.conf import settings
from django.utils.text import slugify


class ResearchCategory(models.Model):
    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=80, default="bi-compass", help_text="Bootstrap icon class")
    color_accent = models.CharField(max_length=20, default="#0B5D87")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Research Categories"
        ordering = ['order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def papers_count(self):
        return self.papers.filter(is_published=True).count()


class ResearchPaper(models.Model):
    title = models.CharField(max_length=350)
    slug = models.SlugField(max_length=380, unique=True, blank=True)
    authors = models.CharField(max_length=400, help_text="e.g. Dr. H. Vance, Prof. E. Larsen, et al.")
    author_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_papers",
        help_text="Uploader or primary registered author"
    )
    institution = models.CharField(max_length=300, blank=True, help_text="Lead Research Institution")
    category = models.ForeignKey(ResearchCategory, on_delete=models.CASCADE, related_name="papers")
    publication_date = models.DateField()
    journal_name = models.CharField(max_length=250, blank=True, default="Polar Science & Cryosphere Letters")
    volume_issue = models.CharField(max_length=100, blank=True, default="Vol. 14, Issue 2")
    doi = models.CharField(max_length=150, blank=True, verbose_name="DOI", help_text="Digital Object Identifier")
    abstract = models.TextField()
    keywords = models.CharField(max_length=400, help_text="Comma-separated keywords (e.g. ice shelf, albedo, calving, Thwaites)")
    pdf_file = models.FileField(upload_to='research_papers/%Y/%m/', blank=True, null=True)
    dataset_url = models.URLField(blank=True, help_text="Public repository link (Zenodo, PANGAEA, NSIDC)")
    
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    views_count = models.PositiveIntegerField(default=0)
    downloads_count = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-publication_date', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:300]
            candidate = base_slug
            idx = 1
            while ResearchPaper.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{idx}"
                idx += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def keyword_list(self):
        return [k.strip() for k in self.keywords.split(',') if k.strip()]

    def generate_bibtex(self):
        year = self.publication_date.year if self.publication_date else 2026
        clean_authors = self.authors.replace('&', 'and')
        clean_title = self.title.replace('"', "''")
        return f"""@article{{polar_{self.id}_{year},
  author = {{{clean_authors}}},
  title = {{{clean_title}}},
  journal = {{{self.journal_name or 'International Polar Science Repository'}}},
  year = {{{year}}},
  volume = {{{self.volume_issue}}},
  doi = {{{self.doi or '10.1016/j.polar.2026'}}},
  url = {{https://polarscience.org/research/{self.slug}/}}
}}"""

    def generate_apa_citation(self):
        year = self.publication_date.year if self.publication_date else 2026
        return f"{self.authors} ({year}). {self.title}. {self.journal_name or 'Polar Science Journal'}, {self.volume_issue}. https://doi.org/{self.doi or '10.1016/polar.2026'}"


class ResearchBookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="paper_bookmarks")
    paper = models.ForeignKey(ResearchPaper, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'paper')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.paper.title[:40]}"


class DownloadLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="downloads")
    paper = models.ForeignKey(ResearchPaper, on_delete=models.CASCADE, related_name="download_logs")
    downloaded_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-downloaded_at']

    def __str__(self):
        return f"{self.paper.title[:30]} by {self.user.username if self.user else 'Guest'}"

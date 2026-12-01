from django.db import models
from django.conf import settings
from django.utils.text import slugify


class EducationalResource(models.Model):
    TYPE_GUIDE = 'guide'
    TYPE_CURRICULUM = 'curriculum'
    TYPE_WORKSHEET = 'worksheet'
    TYPE_INFOGRAPHIC = 'infographic'
    TYPE_DATASET = 'dataset'

    TYPE_CHOICES = [
        (TYPE_GUIDE, 'Field & Study Guide'),
        (TYPE_CURRICULUM, 'Educator Teaching Module'),
        (TYPE_WORKSHEET, 'Student Activity Worksheet'),
        (TYPE_INFOGRAPHIC, 'Visual Reference Chart'),
        (TYPE_DATASET, 'Educational Mini-Dataset'),
    ]

    AUDIENCE_ALL = 'all'
    AUDIENCE_K12 = 'k12'
    AUDIENCE_COLLEGE = 'college'
    AUDIENCE_EDUCATOR = 'educator'

    AUDIENCE_CHOICES = [
        (AUDIENCE_ALL, 'General Public & Lifelong Learners'),
        (AUDIENCE_K12, 'Primary & Secondary School (K-12)'),
        (AUDIENCE_COLLEGE, 'University & Undergraduate'),
        (AUDIENCE_EDUCATOR, 'Educators & STEM Instructors'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    resource_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default=TYPE_GUIDE)
    target_audience = models.CharField(max_length=30, choices=AUDIENCE_CHOICES, default=AUDIENCE_ALL)
    subject_area = models.CharField(max_length=150, help_text="e.g. Glacial Dynamics, Polar Ocean Ecosystems, Climate Systems")
    description = models.TextField()
    learning_outcomes = models.TextField(blank=True, help_text="Key takeaways and curriculum alignment")
    file = models.FileField(upload_to='educational_resources/%Y/', blank=True, null=True)
    file_size_display = models.CharField(max_length=50, blank=True, default="PDF (2.4 MB)")
    external_url = models.URLField(blank=True)
    downloads_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:250]
            candidate = base_slug
            idx = 1
            while EducationalResource.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{idx}"
                idx += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_resource_type_display()}] {self.title}"


class Quiz(models.Model):
    DIFF_BEGINNER = 'beginner'
    DIFF_INTERMEDIATE = 'intermediate'
    DIFF_ADVANCED = 'advanced'

    DIFF_CHOICES = [
        (DIFF_BEGINNER, 'Foundational (General Public & Students)'),
        (DIFF_INTERMEDIATE, 'Intermediate (University / STEM)'),
        (DIFF_ADVANCED, 'Advanced Cryospheric Scientist'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    difficulty = models.CharField(max_length=20, choices=DIFF_CHOICES, default=DIFF_BEGINNER)
    badge_title = models.CharField(max_length=100, default="Polar Science Champion")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Quizzes"
        ordering = ['difficulty', 'id']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def questions_count(self):
        return self.questions.count()


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()
    explanation = models.TextField(help_text="Detailed scientific explanation revealed after submission")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.quiz.title} - Q: {self.question_text[:50]}"


class QuizOption(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name="options")
    option_text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.option_text} ({'Correct' if self.is_correct else 'Incorrect'})"


class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="quiz_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveIntegerField()
    total_questions = models.PositiveIntegerField()
    percentage = models.FloatField()
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.user.username if self.user else 'Guest'} - {self.quiz.title} ({self.percentage}%)"

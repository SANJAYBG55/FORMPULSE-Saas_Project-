from django.db import models
from django.utils.text import slugify
from django.conf import settings
import uuid
import random
import string


def generate_slug():
    """Generate a random slug for surveys."""
    chars = string.ascii_lowercase + string.digits
    return ''.join(random.choice(chars) for _ in range(8))


class Survey(models.Model):
    """Survey model for collecting feedback."""

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('ACTIVE', 'Active'),
        ('CLOSED', 'Closed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='surveys'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    slug = models.SlugField(unique=True, max_length=100, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    is_active = models.BooleanField(default=True)

    # Customization options
    thank_you_message = models.TextField(
        default="Thank you for your feedback!",
        help_text="Message shown after survey submission"
    )
    primary_color = models.CharField(max_length=7, default='#4F46E5')

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Survey'
        verbose_name_plural = 'Surveys'

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:50] if self.title else ''
            unique_suffix = generate_slug()
            self.slug = f"{base_slug}-{unique_suffix}" if base_slug else unique_suffix
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def response_count(self):
        """Get total number of responses."""
        return self.responses.count()

    def question_count(self):
        """Get total number of questions."""
        return self.questions.count()

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('surveys:survey_detail', kwargs={'pk': self.pk})

    def get_public_url(self):
        from django.urls import reverse
        return reverse('surveys:public_survey', kwargs={'slug': self.slug})


class Question(models.Model):
    """Question model for surveys."""

    QUESTION_TYPES = [
        ('TEXT', 'Short Text'),
        ('TEXTAREA', 'Long Text'),
        ('CHOICE', 'Multiple Choice'),
        ('RATING', 'Rating (1-5)'),
        ('YES_NO', 'Yes/No'),
        ('EMAIL', 'Email'),
        ('NUMBER', 'Number'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    survey = models.ForeignKey(
        Survey,
        on_delete=models.CASCADE,
        related_name='questions'
    )
    text = models.CharField(max_length=500, help_text="The question text")
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='TEXT')
    options = models.JSONField(
        blank=True,
        null=True,
        help_text="Options for multiple choice questions (as list)"
    )
    order = models.PositiveIntegerField(default=0)
    is_required = models.BooleanField(default=False)
    placeholder = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'created_at']
        verbose_name = 'Question'
        verbose_name_plural = 'Questions'

    def __str__(self):
        return f"{self.survey.title} - Q{self.order}: {self.text[:50]}"

    def get_type_icon(self):
        """Return icon class for question type."""
        icons = {
            'TEXT': 'type',
            'TEXTAREA': 'align-left',
            'CHOICE': 'list',
            'RATING': 'star',
            'YES_NO': 'check-circle',
            'EMAIL': 'mail',
            'NUMBER': 'hash',
        }
        return icons.get(self.question_type, 'help-circle')


class Response(models.Model):
    """Response model for survey submissions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    survey = models.ForeignKey(
        Survey,
        on_delete=models.CASCADE,
        related_name='responses'
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    respondent_ip = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    is_complete = models.BooleanField(default=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Response'
        verbose_name_plural = 'Responses'

    def __str__(self):
        return f"Response to {self.survey.title} at {self.submitted_at.strftime('%Y-%m-%d %H:%M')}"


class Answer(models.Model):
    """Answer model for individual question responses."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    response = models.ForeignKey(
        Response,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    value = models.TextField(help_text="The answer value")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['question__order']
        verbose_name = 'Answer'
        verbose_name_plural = 'Answers'

    def __str__(self):
        return f"Answer to '{self.question.text[:30]}': {self.value[:50]}"

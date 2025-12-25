from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom User model with additional fields for SaaS functionality."""

    PLAN_CHOICES = [
        ('FREE', 'Free'),
        ('PRO', 'Pro'),
        ('ENTERPRISE', 'Enterprise'),
    ]

    email = models.EmailField(unique=True)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default='FREE')
    company_name = models.CharField(max_length=100, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Make email required for login
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return self.email

    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    def get_survey_limit(self):
        """Return the survey limit based on user's plan."""
        limits = {
            'FREE': 3,
            'PRO': 50,
            'ENTERPRISE': 999,
        }
        return limits.get(self.plan, 3)

    def get_response_limit(self):
        """Return the response limit per survey based on user's plan."""
        limits = {
            'FREE': 100,
            'PRO': 10000,
            'ENTERPRISE': 999999,
        }
        return limits.get(self.plan, 100)

    def can_create_survey(self):
        """Check if user can create more surveys."""
        current_count = self.surveys.count()
        return current_count < self.get_survey_limit()

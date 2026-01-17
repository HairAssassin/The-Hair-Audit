from django.db import models
from django.conf import settings
from django.utils import timezone


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=10, blank=False)
    goals = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.full_name} ({self.user.username})"

    @property
    def email(self):
        return self.user.email


class Question(models.Model):
    TEXT = "text"
    SINGLE = "single"
    MULTI = "multi"

    QUESTION_TYPES = [
        (TEXT, "Text"),
        (SINGLE, "Single choice"),
        (MULTI, "Multi choice"),
    ]

    text = models.CharField(max_length=255)
    help_text = models.CharField(max_length=255, blank=True)
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default=SINGLE)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.order}. {self.text}"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    label = models.CharField(max_length=120)
    value = models.CharField(max_length=120)  # store normalized value like "low", "moderate", "high"
    order = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:
        return f"{self.question_id}: {self.label}"


class Submission(models.Model):
    DRAFT = 'draft'
    SUBMITTED = 'submitted'
    
    STATUS_CHOICES = [
        (DRAFT, 'Draft'),
        (SUBMITTED, 'Submitted'),
    ]
    
    PENDING = 'pending'
    REVIEWED = 'reviewed'
    
    REVIEW_STATUS_CHOICES = [
        (PENDING, 'Pending Review'),
        (REVIEWED, 'Reviewed'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=DRAFT)
    created_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    review_status = models.CharField(max_length=20, choices=REVIEW_STATUS_CHOICES, default=PENDING)

    def __str__(self) -> str:
        return f"Submission {self.pk} by {self.user.username}"

    @property
    def is_completed(self) -> bool:
        return self.completed_at is not None
    
    @property
    def has_reviews(self) -> bool:
        return self.reviews.exists()


class Review(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews_given")
    review_notes = models.TextField(help_text="Professional recommendations and feedback")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"Review by {self.reviewer.username} on Submission {self.submission_id}"


class Answer(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    # store either free text or choice value(s)
    text_value = models.TextField(blank=True)
    # for SINGLE store one value; for MULTI store comma-separated values (simple starter)
    choice_values = models.CharField(max_length=500, blank=True)

    class Meta:
        unique_together = ("submission", "question")

    def get_display_value(self):
        """Return properly formatted answer for display"""
        if self.question.question_type == 'text':
            return self.text_value or "No answer"
        elif self.choice_values:
            # Split comma-separated values and join with proper formatting
            choices = [c.strip() for c in self.choice_values.split(',') if c.strip()]
            if len(choices) > 1:
                return ", ".join(choices)
            return choices[0] if choices else "No answer"
        return "No answer"

    def __str__(self) -> str:
        return f"{self.submission_id} - Q{self.question_id}"


def submission_upload_path(instance, filename: str) -> str:
    return f"hair_uploads/submission_{instance.submission_id}/{filename}"


class SubmissionImage(models.Model):
    submission = models.OneToOneField(Submission, on_delete=models.CASCADE, related_name="image")
    image = models.ImageField(upload_to=submission_upload_path)
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"Image for submission {self.submission_id}"

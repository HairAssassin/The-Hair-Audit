from django.contrib import admin
from .models import Profile, Question, Choice, Submission, Answer, SubmissionImage, Review

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 1

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]
    list_display = ["order", "text", "question_type", "is_active"]

class AnswerInline(admin.TabularInline):
    model = Answer
    readonly_fields = ["question", "text_value", "choice_values"]
    extra = 0

class ReviewInline(admin.TabularInline):
    model = Review
    readonly_fields = ["reviewer", "review_notes", "created_at"]
    extra = 0

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ["user", "created_at", "review_status", "is_completed"]
    list_filter = ["review_status", "created_at"]
    inlines = [AnswerInline, ReviewInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["submission", "reviewer", "created_at"]
    list_filter = ["created_at", "reviewer"]
    readonly_fields = ["created_at"]

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "email", "full_name", "phone"]

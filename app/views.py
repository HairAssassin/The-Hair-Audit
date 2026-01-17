from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User, Group
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView, DetailView, UpdateView, ListView, DeleteView
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.db.models import Q

from .forms import ProfileForm, AnswerForm, SubmissionImageForm, SignUpForm, StaffForm, ReviewForm, ClientForm
from .models import Profile, Question, Submission, Answer, SubmissionImage, Review
from django.contrib.auth import login, logout
from django.views.generic import CreateView


class StaffRequiredMixin(UserPassesTestMixin):
    """Mixin to require staff or superuser access"""
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class SuperUserRequiredMixin(UserPassesTestMixin):
    """Mixin to require superuser access"""
    def test_func(self):
        return self.request.user.is_superuser


class CustomLoginView(LoginView):
    template_name = "auth/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user
        if user.is_superuser:
            return reverse_lazy("admin_dashboard")
        elif user.is_staff:
            return reverse_lazy("staff_dashboard")
        else:
            return reverse_lazy("client_dashboard")
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['show_remember_me'] = True
        return context
    
    def form_valid(self, form):
        messages.success(self.request, f"Welcome back, {form.get_user().username}!")
        return super().form_valid(form)

class SignUpView(CreateView):
    form_class = SignUpForm
    success_url = reverse_lazy("client_dashboard")
    template_name = "auth/signup.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("client_dashboard")
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        # Save the user
        user = form.save()
        
        # Create profile with full name and phone
        Profile.objects.create(
            user=user,
            full_name=form.cleaned_data.get('full_name'),
            phone=form.cleaned_data.get('phone')
        )
        
        messages.success(self.request, f"Welcome to The Hair Audit, {user.username}! Your account has been created.")
        
        # Auto-login the user
        login(self.request, user)
        return redirect(self.success_url)


def custom_logout(request):
    messages.info(request, "You've been logged out successfully.")
    logout(request)
    return redirect("landing")


class LandingView(TemplateView):
    template_name = "pages/landing.html"


class ClientDashboardView(LoginRequiredMixin, TemplateView):
    """Dashboard for regular clients only"""
    template_name = "pages/client_dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        # Redirect staff/admin to their dashboards
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        elif request.user.is_staff:
            return redirect('staff_dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        submission = Submission.objects.filter(
            user=self.request.user
        ).order_by("-created_at").first()
        
        if submission and submission.review_status == Submission.PENDING and submission.reviews.exists():
            submission.review_status = Submission.REVIEWED
            submission.save(update_fields=['review_status'])
            
        ctx["latest_submission"] = submission
        
        # Count draft and submitted audits separately
        ctx["draft_count"] = Submission.objects.filter(
            user=self.request.user,
            status=Submission.DRAFT
        ).count()
        ctx["submitted_count"] = Submission.objects.filter(
            user=self.request.user,
            status=Submission.SUBMITTED
        ).count()
        
        ctx["profile"] = Profile.objects.filter(user=self.request.user).first()
        return ctx


class StaffDashboardView(LoginRequiredMixin, StaffRequiredMixin, TemplateView):
    """Dashboard for staff members only"""
    template_name = "pages/staff_dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        
        # Get submissions that are pending AND not yet reviewed by this user
        reviewed_submission_ids = Review.objects.filter(
            reviewer=self.request.user
        ).values_list('submission_id', flat=True)
        
        ctx['pending_reviews'] = Submission.objects.filter(
            review_status=Submission.PENDING,
            status=Submission.SUBMITTED,
            completed_at__isnull=False
        ).exclude(id__in=reviewed_submission_ids).count()
        
        ctx['my_reviews'] = Review.objects.filter(reviewer=self.request.user).count()
        return ctx


class AdminDashboardView(LoginRequiredMixin, SuperUserRequiredMixin, TemplateView):
    """Dashboard for super admin only"""
    template_name = "pages/admin_dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['staff_count'] = User.objects.filter(is_staff=True, is_superuser=False).count()
        ctx['client_count'] = User.objects.filter(is_staff=False, is_superuser=False).count()
        
        # For admin, show total pending submissions (not personalized)
        ctx['pending_reviews'] = Submission.objects.filter(
            review_status=Submission.PENDING,
            status=Submission.SUBMITTED,
            completed_at__isnull=False
        ).count()
        
        ctx['total_submissions'] = Submission.objects.filter(
            status=Submission.SUBMITTED,
            completed_at__isnull=False
        ).count()
        return ctx


class ProfileDetailView(LoginRequiredMixin, DetailView):
    context_object_name = "profile"

    def get_template_names(self):
        if self.request.user.is_superuser:
            return ["pages/admin_profile_detail.html"]
        elif self.request.user.is_staff:
            return ["pages/staff_profile_detail.html"]
        return ["pages/client_profile_detail.html"]

    def get_object(self, queryset=None):
        profile, _ = Profile.objects.get_or_create(
            user=self.request.user,
            defaults={"full_name": self.request.user.get_full_name() or self.request.user.username},
        )
        return profile


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    context_object_name = "profile"

    def get_template_names(self):
        if self.request.user.is_superuser:
            return ["pages/admin_profile_form.html"]
        elif self.request.user.is_staff:
            return ["pages/staff_profile_form.html"]
        return ["pages/client_profile_form.html"]

    def get_object(self, queryset=None):
        profile, _ = Profile.objects.get_or_create(
            user=self.request.user,
            defaults={"full_name": self.request.user.get_full_name() or self.request.user.username},
        )
        return profile

    def get_success_url(self):
        # Redirect based on user role
        if self.request.user.is_superuser:
            return reverse("admin_dashboard")
        elif self.request.user.is_staff:
            return reverse("staff_dashboard")
        return reverse("client_dashboard")
    
    def form_valid(self, form):
        messages.success(self.request, "Your profile has been updated successfully.")
        return super().form_valid(form)


class ProfileDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    success_url = reverse_lazy("landing")
    template_name = "pages/profile_confirm_delete.html"

    def get_object(self, queryset=None):
        return self.request.user

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Your account has been deleted successfully.")
        response = super().delete(request, *args, **kwargs)
        logout(request)
        return response


# ---------- Assessment Flow ----------

def _active_questions():
    return Question.objects.filter(is_active=True).order_by("order", "id")


class AuditStartView(LoginRequiredMixin, TemplateView):
    template_name = "pages/audit_start.html"

    def post(self, request, *args, **kwargs):
        submission = Submission.objects.create(user=request.user)
        first_step = 1
        return redirect("audit_step", step=first_step, submission_id=submission.pk)


class AuditStepView(LoginRequiredMixin, TemplateView):
    template_name = "pages/audit_step.html"

    def get(self, request, step: int, submission_id: int, *args, **kwargs):
        submission = get_object_or_404(Submission, pk=submission_id, user=request.user)
        questions = list(_active_questions())
        total_steps = len(questions) + 1  # +1 for optional photo step

        # Handle case when no questions exist
        if len(questions) == 0:
            messages.warning(request, "No questions are currently available. Please contact support.")
            return redirect("dashboard")

        if step < 1:
            return redirect("audit_step", step=1, submission_id=submission.pk)

        # photo step
        if step == total_steps:
            form = SubmissionImageForm()
            return self.render_to_response({
                "step": step,
                "total_steps": total_steps,
                "progress_percent": int((step / total_steps) * 100),
                "submission": submission,
                "is_photo_step": True,
                "form": form,
            })

        # normal question step
        if step > len(questions):
            return redirect("audit_review", submission_id=submission.pk)

        question = questions[step - 1]
        existing = Answer.objects.filter(submission=submission, question=question).first()

        initial = {}
        if existing:
            if question.question_type == Question.TEXT:
                initial["answer"] = existing.text_value
            elif question.question_type == Question.SINGLE:
                initial["answer"] = existing.choice_values
            else:
                initial["answer"] = existing.choice_values.split(",") if existing.choice_values else []

        form = AnswerForm(question, initial=initial)

        return self.render_to_response({
            "step": step,
            "total_steps": total_steps,
            "progress_percent": int((step / total_steps) * 100),
            "submission": submission,
            "question": question,
            "form": form,
            "is_photo_step": False,
        })

    @transaction.atomic
    def post(self, request, step: int, submission_id: int, *args, **kwargs):
        submission = get_object_or_404(Submission, pk=submission_id, user=request.user)
        questions = list(_active_questions())
        total_steps = len(questions) + 1

        # photo step submit
        if step == total_steps:
            # Allow skipping photo upload
            if 'image' in request.FILES:
                form = SubmissionImageForm(request.POST, request.FILES)
                if form.is_valid():
                    SubmissionImage.objects.update_or_create(
                        submission=submission,
                        defaults={"image": form.cleaned_data["image"], "uploaded_at": timezone.now()},
                    )
                    return redirect("audit_review", submission_id=submission.pk)
                # If form invalid, show errors
                return self.render_to_response({
                    "step": step,
                    "total_steps": total_steps,
                    "progress_percent": int((step / total_steps) * 100),
                    "submission": submission,
                    "is_photo_step": True,
                    "form": form,
                })
            else:
                # No image uploaded, skip to review
                return redirect("audit_review", submission_id=submission.pk)

        # question submit
        question = questions[step - 1]
        form = AnswerForm(question, request.POST)

        if not form.is_valid():
            return self.render_to_response({
                "step": step,
                "total_steps": total_steps,
                "progress_percent": int((step / total_steps) * 100),
                "submission": submission,
                "question": question,
                "form": form,
                "is_photo_step": False,
            })

        val = form.cleaned_data["answer"]

        answer, _ = Answer.objects.get_or_create(submission=submission, question=question)
        if question.question_type == Question.TEXT:
            answer.text_value = val
            answer.choice_values = ""
        elif question.question_type == Question.SINGLE:
            answer.choice_values = val
            answer.text_value = ""
        else:
            answer.choice_values = ",".join(val)
            answer.text_value = ""
        answer.save()

        # go next step
        next_step = step + 1
        return redirect("audit_step", step=next_step, submission_id=submission.pk)


class AuditReviewView(LoginRequiredMixin, TemplateView):
    template_name = "pages/audit_review.html"

    def get(self, request, submission_id: int, *args, **kwargs):
        submission = get_object_or_404(Submission, pk=submission_id, user=request.user)
        answers = submission.answers.select_related("question").order_by("question__order", "question__id")

        image_url = submission.image.image.url if hasattr(submission, "image") else None

        formatted = []
        for a in answers:
            if a.question.question_type == Question.TEXT:
                value = a.text_value
            else:
                value = a.choice_values
            formatted.append({"question": a.question.text, "value": value})

        return self.render_to_response({
            "submission": submission,
            "answers": formatted,
            "image_url": image_url,
        })

    def post(self, request, submission_id: int, *args, **kwargs):
        submission = get_object_or_404(Submission, pk=submission_id, user=request.user)
        
        # Mark as submitted
        submission.status = Submission.SUBMITTED
        submission.completed_at = timezone.now()
        submission.review_status = Submission.PENDING  # Automatically set to pending review
        submission.save(update_fields=["status", "completed_at", "review_status"])
        
        messages.success(request, "Audit successfully submitted! Our staff will review it soon.")
        return redirect("audit_result", pk=submission.pk)


class AuditSaveDraftView(LoginRequiredMixin, TemplateView):
    """Save audit as draft and exit"""
    def get(self, request, submission_id: int, *args, **kwargs):
        submission = get_object_or_404(Submission, pk=submission_id, user=request.user)
        # Ensure it stays as draft
        submission.status = Submission.DRAFT
        submission.save(update_fields=["status", "updated_at"])
        messages.success(request, "Draft saved successfully. You can continue later.")
        return redirect("client_dashboard")


class AuditResultView(LoginRequiredMixin, TemplateView):
    template_name = "pages/audit_result.html"

    def get(self, request, pk: int = None, *args, **kwargs):
        if pk is None:
            submission = Submission.objects.filter(user=request.user).order_by("-created_at").first()
            if not submission:
                return redirect("audit_start")
        else:
            # Staff/admin can view any submission, regular users only their own
            if request.user.is_staff or request.user.is_superuser:
                submission = get_object_or_404(Submission, pk=pk)
            else:
                submission = get_object_or_404(Submission, pk=pk, user=request.user)

        # Ensure status is accurate: if reviews exist, mark as reviewed
        if submission.review_status == Submission.PENDING and submission.reviews.exists():
            submission.review_status = Submission.REVIEWED
            submission.save(update_fields=['review_status'])

        answers = submission.answers.select_related("question").order_by("question__order", "question__id")
        image_url = submission.image.image.url if hasattr(submission, "image") else None
        reviews = submission.reviews.select_related('reviewer__profile').order_by('-created_at')

        return self.render_to_response({
            "submission": submission,
            "answers": answers,
            "image_url": image_url,
            "reviews": reviews,
        })


class AuditHistoryView(LoginRequiredMixin, ListView):
    template_name = "pages/audit_history.html"
    context_object_name = "audits"
    paginate_by = 10

    def get_queryset(self):
        return Submission.objects.filter(user=self.request.user).order_by("-created_at")


class AuditDeleteView(LoginRequiredMixin, DeleteView):
    model = Submission
    template_name = "pages/audit_confirm_delete.html"
    success_url = reverse_lazy("audit_history")
    context_object_name = "audit"

    def get_queryset(self):
        # Only allow users to delete their own submissions
        return Submission.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Audit deleted successfully.")
        return super().delete(request, *args, **kwargs)


# ---------- Staff Management System (Super Admin Only) ----------

class SuperUserRequiredMixin(UserPassesTestMixin):
    """Mixin to restrict access to super admins only"""
    def test_func(self):
        return self.request.user.is_superuser
    
    def handle_no_permission(self):
        messages.error(self.request, "You need to be a super admin to access this page.")
        return redirect("dashboard")


class StaffRequiredMixin(UserPassesTestMixin):
    """Mixin to restrict access to staff and super admin"""
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser
    
    def handle_no_permission(self):
        messages.error(self.request, "You need staff access to view this page.")
        return redirect("dashboard")


class StaffListView(LoginRequiredMixin, SuperUserRequiredMixin, ListView):
    """List all staff members - super admin only"""
    model = User
    template_name = "pages/staff_management.html"
    context_object_name = "staff_members"
    paginate_by = 20
    
    def get_queryset(self):
        return User.objects.filter(is_staff=True, is_superuser=False).select_related('profile').order_by('username')


class StaffCreateView(LoginRequiredMixin, SuperUserRequiredMixin, CreateView):
    """Create new staff account - super admin only"""
    model = User
    form_class = StaffForm
    template_name = "pages/staff_form.html"
    success_url = reverse_lazy("staff_list")
    
    def form_valid(self, form):
        messages.success(self.request, f"Staff account '{form.instance.username}' created successfully!")
        return super().form_valid(form)


class StaffUpdateView(LoginRequiredMixin, SuperUserRequiredMixin, UpdateView):
    """Edit staff account - super admin only"""
    model = User
    form_class = StaffForm
    template_name = "pages/staff_form.html"
    success_url = reverse_lazy("staff_list")
    context_object_name = "staff_user"
    
    def get_queryset(self):
        # Only allow editing staff (not superusers)
        return User.objects.filter(is_staff=True, is_superuser=False)
    
    def form_valid(self, form):
        messages.success(self.request, f"Staff account '{form.instance.username}' updated successfully!")
        return super().form_valid(form)


class StaffDeleteView(LoginRequiredMixin, SuperUserRequiredMixin, DeleteView):
    """Delete staff account - super admin only"""
    model = User
    template_name = "pages/staff_confirm_delete.html"
    success_url = reverse_lazy("staff_list")
    context_object_name = "staff_user"
    
    def get_queryset(self):
        # Only allow deleting staff (not superusers)
        return User.objects.filter(is_staff=True, is_superuser=False)
    
    def delete(self, request, *args, **kwargs):
        username = self.get_object().username
        messages.success(request, f"Staff account '{username}' deleted successfully.")
        return super().delete(request, *args, **kwargs)


# ---------- Review Queue System ----------

class ReviewQueueView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    """Review queue for staff and admin - shows all pending submissions"""
    model = Submission
    template_name = "pages/review_queue.html"
    context_object_name = "submissions"
    paginate_by = 20
    
    def get_queryset(self):
        from django.db.models import Exists, OuterRef
        
        # Subquery to check if current user has reviewed each submission
        user_reviewed = Review.objects.filter(
            submission=OuterRef('pk'),
            reviewer=self.request.user
        )
        
        return Submission.objects.filter(
            review_status=Submission.PENDING,
            status=Submission.SUBMITTED,
            completed_at__isnull=False
        ).select_related('user').prefetch_related('answers__question').annotate(
            user_has_reviewed=Exists(user_reviewed)
        ).order_by('-completed_at')


class AddReviewView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    """Add a review to a submission"""
    model = Review
    form_class = ReviewForm
    template_name = "pages/add_review.html"
    
    def dispatch(self, request, *args, **kwargs):
        self.submission = get_object_or_404(Submission, pk=self.kwargs['pk'])
        
        # Check if this user has already reviewed this submission
        if Review.objects.filter(submission=self.submission, reviewer=request.user).exists():
            # Fix for stuck submissions: if reviewed but still pending, update status
            if self.submission.review_status == Submission.PENDING:
                Submission.objects.filter(pk=self.submission.pk).update(review_status=Submission.REVIEWED)
                messages.success(request, "Submission status updated to Reviewed.")
                return redirect("review_queue")
            
            messages.warning(request, "You have already reviewed this audit.")
            return redirect("review_queue")
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['submission'] = self.submission
        context['answers'] = self.submission.answers.select_related('question').order_by('question__order')
        return context
    
    def form_valid(self, form):
        review = form.save(commit=False)
        review.submission = self.submission
        review.reviewer = self.request.user
        review.save()
        
        # Update status to reviewed so it clears from dashboards
        Submission.objects.filter(pk=self.submission.pk).update(review_status=Submission.REVIEWED)
        
        messages.success(self.request, "Review added successfully!")
        return redirect("review_queue")


# ==================== CLIENT MANAGEMENT VIEWS ====================

class ClientListView(LoginRequiredMixin, SuperUserRequiredMixin, ListView):
    """Admin-only view to list all clients"""
    model = User
    template_name = "pages/client_management.html"
    context_object_name = "clients"
    paginate_by = 20
    
    def get_queryset(self):
        return User.objects.filter(
            is_staff=False, 
            is_superuser=False
        ).select_related('profile').order_by('-date_joined')


class ClientDetailView(LoginRequiredMixin, SuperUserRequiredMixin, DetailView):
    """Admin-only view to see client details"""
    model = User
    template_name = "pages/client_detail.html"
    context_object_name = "client"
    
    def get_queryset(self):
        return User.objects.filter(
            is_staff=False, 
            is_superuser=False
        ).select_related('profile').prefetch_related('submissions__reviews')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        client = self.object
        # Ensure 'client' is in context
        context['client'] = client
        context['total_audits'] = client.submissions.count()
        context['completed_audits'] = client.submissions.filter(review_status='reviewed').count()
        context['recent_audits'] = client.submissions.order_by('-created_at')[:5]
        return context


class ClientUpdateView(LoginRequiredMixin, SuperUserRequiredMixin, UpdateView):
    """Admin-only view to edit client information"""
    model = User
    form_class = ClientForm
    template_name = "pages/client_form.html"
    context_object_name = "client"
    
    def get_queryset(self):
        return User.objects.filter(
            is_staff=False, 
            is_superuser=False
        ).select_related('profile')
    
    def get_object(self, queryset=None):
        # Get the User object
        user = super().get_object(queryset)
        # Return the user's profile for the form
        return user.profile
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add the user object to context for template
        context['client'] = self.object.user
        return context
    
    def get_success_url(self):
        messages.success(self.request, "Client information updated successfully!")
        return reverse("client_detail", kwargs={'pk': self.object.user.pk})


class ClientDeleteView(LoginRequiredMixin, SuperUserRequiredMixin, DeleteView):
    """Admin-only view to delete client account"""
    model = User
    template_name = "pages/client_confirm_delete.html"
    success_url = reverse_lazy("client_list")
    
    def get_queryset(self):
        return User.objects.filter(is_staff=False, is_superuser=False)
    
    def delete(self, request, *args, **kwargs):
        user = self.get_object()
        messages.success(request, f"Client account '{user.username}' has been deleted.")
        return super().delete(request, *args, **kwargs)

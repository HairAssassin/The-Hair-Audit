"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

from app.views import (
    SignUpView,
    CustomLoginView,
    LandingView,
    ClientDashboardView,
    StaffDashboardView,
    AdminDashboardView,
    ProfileDetailView,
    ProfileUpdateView,
    ProfileDeleteView,
    AuditStartView,
    AuditStepView,
    AuditReviewView,
    AuditSaveDraftView,
    AuditResultView,
    AuditHistoryView,
    AuditDeleteView,
    StaffListView,
    StaffCreateView,
    StaffUpdateView,
    StaffDeleteView,
    ReviewQueueView,
    AddReviewView,
    ClientListView,
    ClientDetailView,
    ClientUpdateView,
    ClientDeleteView,
    custom_logout,
)

urlpatterns = [
    # Admin Dashboard - Must come BEFORE Django admin to avoid catch-all conflict
    path("admin/dashboard/", AdminDashboardView.as_view(), name="admin_dashboard"),
    
    # Admin Password Change
    path("admin/change-password/", 
         auth_views.PasswordChangeView.as_view(
             template_name="pages/admin_password_change.html",
             success_url="/admin/dashboard/"
         ), 
         name="admin_password_change"),
    
    # Staff Management (Super Admin Only) - Must come BEFORE admin/ to avoid conflict
    path("admin/staff/", StaffListView.as_view(), name="staff_list"),
    path("admin/staff/create/", StaffCreateView.as_view(), name="staff_create"),
    path("admin/staff/<int:pk>/edit/", StaffUpdateView.as_view(), name="staff_edit"),
    path("admin/staff/<int:pk>/delete/", StaffDeleteView.as_view(), name="staff_delete"),
    
    # Client Management (Super Admin Only) - Must come BEFORE admin/ to avoid conflict
    path("admin/clients/", ClientListView.as_view(), name="client_list"),
    path("admin/clients/<int:pk>/", ClientDetailView.as_view(), name="client_detail"),
    path("admin/clients/<int:pk>/edit/", ClientUpdateView.as_view(), name="client_edit"),
    path("admin/clients/<int:pk>/delete/", ClientDeleteView.as_view(), name="client_delete"),
    
    # Django Admin Panel
    path("admin/", admin.site.urls),

    # Auth
    path("login/", CustomLoginView.as_view(), name="login"),
    path("logout/", custom_logout, name="logout"),
    path("signup/", SignUpView.as_view(), name="signup"),
    
    # Password Reset
    path("password-reset/", auth_views.PasswordResetView.as_view(template_name="auth/password_reset.html"), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(template_name="auth/password_reset_done.html"), name="password_reset_done"),
    path("password-reset-confirm/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(template_name="auth/password_reset_confirm.html"), name="password_reset_confirm"),
    path("password-reset-complete/", auth_views.PasswordResetCompleteView.as_view(template_name="auth/password_reset_complete.html"), name="password_reset_complete"),

    # Public / core pages
    path("", LandingView.as_view(), name="landing"),
    
    # Dashboards (role-specific)
    path("dashboard/", ClientDashboardView.as_view(), name="client_dashboard"),
    path("staff/dashboard/", StaffDashboardView.as_view(), name="staff_dashboard"),
    
    # Legacy redirect for old dashboard URL
    path("dashboard/", ClientDashboardView.as_view(), name="dashboard"),

    # Profile
    path("profile/", ProfileDetailView.as_view(), name="profile_detail"),
    path("profile/edit/", ProfileUpdateView.as_view(), name="profile_edit"),
    path("profile/delete/", ProfileDeleteView.as_view(), name="profile_delete"),

    # Audit flow (MUST match your view signatures)
    path("audit/start/", AuditStartView.as_view(), name="audit_start"),
    path("audit/<int:submission_id>/step/<int:step>/", AuditStepView.as_view(), name="audit_step"),
    path("audit/<int:submission_id>/save-draft/", AuditSaveDraftView.as_view(), name="audit_save_draft"),
    path("audit/<int:submission_id>/review/", AuditReviewView.as_view(), name="audit_review"),
    path("audit/result/<int:pk>/", AuditResultView.as_view(), name="audit_result"),
    path("audit/result/", AuditResultView.as_view(), name="audit_result"),
    path("audit/history/", AuditHistoryView.as_view(), name="audit_history"),
    path("audit/<int:pk>/delete/", AuditDeleteView.as_view(), name="audit_delete"),
    
    # Review Queue (Staff & Admin)
    path("reviews/", ReviewQueueView.as_view(), name="review_queue"),
    path("reviews/<int:pk>/add/", AddReviewView.as_view(), name="add_review"),
]

# Serve uploads in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
import re
from .models import Profile, SubmissionImage, Question, Review

class SignUpForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=20,
        required=True,
        help_text="Your full name (letters and spaces only, max 20 characters).",
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': 'John Doe',
            'pattern': '^[A-Za-z\\s]+$',
            'maxlength': '20'
        })
    )
    
    phone = forms.CharField(
        max_length=10,
        required=True,
        help_text="Your 10-digit phone number (numbers only).",
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': '1234567890',
            'pattern': '\\d{10}',
            'maxlength': '10'
        })
    )
    
    email = forms.EmailField(
        required=True,
        help_text="We'll use this for password recovery.",
        widget=forms.EmailInput(attrs={
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': 'your@email.com'
        })
    )
    
    class Meta:
        model = User
        fields = ("full_name", "phone", "username", "email", "password1", "password2")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        common_classes = "w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300"
        
        self.fields['username'].widget.attrs.update({
            'class': common_classes,
            'placeholder': 'Choose a username',
            'pattern': '^(?=.*[A-Za-z])(?=.*\\d)[A-Za-z\\d]+$',
            'maxlength': '20'
        })
        self.fields['username'].max_length = 20
        self.fields['username'].help_text = 'Must contain at least one letter and one number (max 20 characters).'
        
        self.fields['password1'].widget.attrs.update({
            'class': common_classes,
            'placeholder': 'Create a password'
        })
        self.fields['password1'].help_text = 'Must be at least 8 characters with letters and numbers.'
        
        self.fields['password2'].widget.attrs.update({
            'class': common_classes,
            'placeholder': 'Confirm your password'
        })
        self.fields['password2'].help_text = ''
    
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        if not re.match(r'^[A-Za-z\s]+$', full_name):
            raise ValidationError('Full name must contain only letters and spaces.')
        if len(full_name) > 20:
            raise ValidationError('Full name cannot exceed 20 characters.')
        return full_name
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not re.match(r'^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]+$', username):
            raise ValidationError('Username must contain at least one letter and one number (alphanumeric only).')
        if len(username) > 20:
            raise ValidationError('Username cannot exceed 20 characters.')
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            raise ValidationError('This username is already taken.')
        return username
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\d{10}$', phone):
            raise ValidationError('Phone number must be exactly 10 digits (numbers only).')
        return phone
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class ProfileForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        help_text="Your email address for login and password recovery."
    )
    
    class Meta:
        model = Profile
        fields = ["full_name", "email", "phone", "goals", "notes"]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Match the styling from the HTML template
        common_classes = "w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300"
        
        self.fields['full_name'].widget.attrs.update({
            'class': common_classes,
            'pattern': '^[A-Za-z\\s]+$',
            'maxlength': '20'
        })
        self.fields['full_name'].max_length = 20
        
        self.fields['email'].widget.attrs.update({'class': common_classes})
        
        self.fields['phone'].widget.attrs.update({
            'class': common_classes,
            'pattern': '\\d{10}',
            'maxlength': '10',
            'placeholder': '1234567890'
        })
        self.fields['phone'].required = True
        
        self.fields['goals'].widget.attrs.update({
            'class': common_classes, 
            'rows': 3, 
            'placeholder': "Example: healthier ends, less breakage, length retention"
        })
        self.fields['notes'].widget.attrs.update({
            'class': common_classes, 
            'rows': 4, 
            'placeholder': "Example: sensitive scalp, allergies, product preferences"
        })
        
        # Pre-populate email from user
        if self.instance and self.instance.user:
            self.fields['email'].initial = self.instance.user.email
    
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        if not re.match(r'^[A-Za-z\s]+$', full_name):
            raise ValidationError('Full name must contain only letters and spaces.')
        if len(full_name) > 20:
            raise ValidationError('Full name cannot exceed 20 characters.')
        return full_name
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\d{10}$', phone):
            raise ValidationError('Phone number must be exactly 10 digits (numbers only).')
        return phone
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        # Update user's email
        if self.instance and self.instance.user:
            self.instance.user.email = self.cleaned_data['email']
            if commit:
                self.instance.user.save()
        if commit:
            profile.save()
        return profile

class SubmissionImageForm(forms.ModelForm):
    class Meta:
        model = SubmissionImage
        fields = ["image"]

class AnswerForm(forms.Form):
    def __init__(self, question, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.question = question
        
        if question.question_type == Question.TEXT:
            self.fields['answer'] = forms.CharField(
                widget=forms.Textarea(attrs={'rows': 3, 'class': 'w-full rounded-xl border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500'}),
                required=True
            )
        elif question.question_type == Question.SINGLE:
            choices = [(c.value, c.label) for c in question.choices.order_by('order')]
            self.fields['answer'] = forms.ChoiceField(
                choices=choices,
                widget=forms.RadioSelect(attrs={'class': 'h-4 w-4 border-gray-300 text-indigo-600 focus:ring-indigo-500'}),
                required=True
            )
        elif question.question_type == Question.MULTI:
            choices = [(c.value, c.label) for c in question.choices.order_by('order')]
            self.fields['answer'] = forms.MultipleChoiceField(
                choices=choices,
                widget=forms.CheckboxSelectMultiple(attrs={'class': 'h-4 w-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500'}),
                required=True
            )


class StaffForm(forms.ModelForm):
    """Form for creating and editing staff accounts"""
    full_name = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': 'Jane Smith',
            'pattern': '^[A-Za-z\\s]+$',
            'maxlength': '20'
        })
    )
    
    phone = forms.CharField(
        max_length=10,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': '1234567890',
            'pattern': '\\d{10}',
            'maxlength': '10'
        })
    )
    
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': 'Leave blank to keep current password'
        }),
        help_text="Leave blank when editing to keep current password."
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'full_name', 'phone', 'password']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': 'staff_username',
            'pattern': '^(?=.*[A-Za-z])(?=.*\\d)[A-Za-z\\d]+$',
            'maxlength': '20'
        })
        self.fields['username'].max_length = 20
        
        self.fields['email'].widget.attrs.update({
            'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
            'placeholder': 'staff@example.com'
        })
        self.fields['email'].required = True
        
        # Pre-populate data from profile if editing
        if self.instance and self.instance.pk:
            try:
                profile = Profile.objects.get(user=self.instance)
                self.fields['full_name'].initial = profile.full_name
                self.fields['phone'].initial = profile.phone
            except Profile.DoesNotExist:
                pass
            # Make password not required for editing
            self.fields['password'].required = False
        else:
            # For new staff creation, password is required
            self.fields['password'].required = True
            self.fields['password'].widget.attrs['placeholder'] = 'Create a password'
            self.fields['password'].help_text = 'Required for new staff accounts.'
    
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        if not re.match(r'^[A-Za-z\s]+$', full_name):
            raise ValidationError('Full name must contain only letters and spaces.')
        if len(full_name) > 20:
            raise ValidationError('Full name cannot exceed 20 characters.')
        return full_name
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not re.match(r'^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]+$', username):
            raise ValidationError('Username must contain at least one letter and one number (alphanumeric only).')
        if len(username) > 20:
            raise ValidationError('Username cannot exceed 20 characters.')
        # Check if username already exists (exclude current user if editing)
        qs = User.objects.filter(username=username)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('This username is already taken.')
        return username
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\d{10}$', phone):
            raise ValidationError('Phone number must be exactly 10 digits (numbers only).')
        return phone
    
    def save(self, commit=True):
        user = super().save(commit=False)
        
        user.email = self.cleaned_data.get('email')
        # Set password (required for new users, optional for editing)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        elif not user.pk:
            # New user must have password
            raise forms.ValidationError("Password is required for new staff accounts.")
        
        # Set staff flag
        user.is_staff = True
        user.is_superuser = False
        
        if commit:
            user.save()
            
            # Create or update profile
            profile, created = Profile.objects.get_or_create(user=user)
            profile.full_name = self.cleaned_data.get('full_name')
            profile.phone = self.cleaned_data.get('phone')
            profile.save()
            
            # Add to Staff group
            staff_group, _ = Group.objects.get_or_create(name='Staff')
            user.groups.add(staff_group)
        
        return user


class ReviewForm(forms.ModelForm):
    """Form for staff to add reviews to submissions"""
    class Meta:
        model = Review
        fields = ['review_notes']
        widgets = {
            'review_notes': forms.Textarea(attrs={
                'class': 'w-full rounded-2xl border border-zinc-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-300',
                'rows': 6,
                'placeholder': 'Provide your professional assessment and recommendations...'
            })
        }


class ClientForm(forms.ModelForm):
    """Form for admin to edit client information"""
    username = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full rounded-xl border border-zinc-200 px-4 py-2.5 text-sm focus:border-zinc-400 focus:outline-none focus:ring-1 focus:ring-zinc-400',
            'pattern': '^(?=.*[A-Za-z])(?=.*\\d)[A-Za-z\\d]+$',
            'maxlength': '20'
        })
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full rounded-xl border border-zinc-200 px-4 py-2.5 text-sm focus:border-zinc-400 focus:outline-none focus:ring-1 focus:ring-zinc-400'
        })
    )
    
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full rounded-xl border border-zinc-200 px-4 py-2.5 text-sm focus:border-zinc-400 focus:outline-none focus:ring-1 focus:ring-zinc-400',
            'placeholder': 'Leave blank to keep current password'
        }),
        help_text='Leave blank if you don\'t want to change the password'
    )
    
    class Meta:
        model = Profile
        fields = ['full_name', 'phone', 'goals', 'notes']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'w-full rounded-xl border border-zinc-200 px-4 py-2.5 text-sm focus:border-zinc-400 focus:outline-none focus:ring-1 focus:ring-zinc-400',
                'pattern': '^[A-Za-z\\s]+$',
                'maxlength': '20'
            }),
            'goals': forms.Textarea(attrs={
                'class': 'w-full rounded-xl border border-zinc-200 px-4 py-2.5 text-sm focus:border-zinc-400 focus:outline-none focus:ring-1 focus:ring-zinc-400',
                'rows': 3
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full rounded-xl border border-zinc-200 px-4 py-2.5 text-sm focus:border-zinc-400 focus:outline-none focus:ring-1 focus:ring-zinc-400',
                'rows': 3
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Instance is a Profile object
        if self.instance and self.instance.pk and self.instance.user:
            self.fields['username'].initial = self.instance.user.username
            self.fields['email'].initial = self.instance.user.email
    
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        if not re.match(r'^[A-Za-z\s]+$', full_name):
            raise ValidationError('Full name must contain only letters and spaces.')
        if len(full_name) > 20:
            raise ValidationError('Full name cannot exceed 20 characters.')
        return full_name
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not re.match(r'^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]+$', username):
            raise ValidationError('Username must contain at least one letter and one number (alphanumeric only).')
        if len(username) > 20:
            raise ValidationError('Username cannot exceed 20 characters.')
        # Check if username already exists (exclude current user)
        if self.instance and self.instance.user:
            qs = User.objects.filter(username=username).exclude(pk=self.instance.user.pk)
            if qs.exists():
                raise ValidationError('This username is already taken.')
        return username
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\d{10}$', phone):
            raise ValidationError('Phone number must be exactly 10 digits (numbers only).')
        return phone
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        # Get the user from the profile
        user = profile.user
        
        # Update username and email
        user.username = self.cleaned_data.get('username')
        user.email = self.cleaned_data.get('email')
        
        # Update password if provided
        new_password = self.cleaned_data.get('new_password')
        if new_password:
            user.set_password(new_password)
        
        if commit:
            user.save()
            profile.save()
        
        return profile

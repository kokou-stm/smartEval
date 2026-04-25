from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import Employee, RegistrationRequest


class EmailLoginForm(forms.Form):
    email = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'votre@email.com',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe',
        })
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        email = self.cleaned_data.get('email')
        password = self.cleaned_data.get('password')
        if email and password:
            self.user = authenticate(self.request, email=email, password=password)
            if self.user is None:
                raise ValidationError("Email ou mot de passe incorrect.")
            if not self.user.is_active:
                raise ValidationError("Ce compte est désactivé. Contactez un administrateur.")
        return self.cleaned_data

    def get_user(self):
        return self.user


class RegistrationForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Choisissez un mot de passe'}),
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Répétez le mot de passe'}),
    )

    class Meta:
        model = RegistrationRequest
        fields = ['first_name', 'last_name', 'email', 'phone', 'job_title', 'department']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'votre@email.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+228 XX XX XX XX'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Distribution Manager'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_email(self):
        email = self.cleaned_data['email']
        if Employee.objects.filter(email__iexact=email).exists():
            raise ValidationError("Un compte avec cet email existe déjà.")
        if RegistrationRequest.objects.filter(email__iexact=email, status='pending').exists():
            raise ValidationError("Une demande d'inscription avec cet email est déjà en attente.")
        return email.lower()

    def clean(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise ValidationError("Les mots de passe ne correspondent pas.")
        if p1 and len(p1) < 8:
            raise ValidationError("Le mot de passe doit contenir au moins 8 caractères.")
        return self.cleaned_data


class ApproveRegistrationForm(forms.ModelForm):
    class Meta:
        model = RegistrationRequest
        fields = ['assigned_level', 'assigned_manager']
        widgets = {
            'assigned_level': forms.Select(attrs={'class': 'form-select'}),
            'assigned_manager': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'assigned_level': 'Niveau hiérarchique',
            'assigned_manager': 'Manager direct (N-1)',
        }


class RejectRegistrationForm(forms.Form):
    reason = forms.CharField(
        label="Motif du refus",
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 3,
            'placeholder': 'Expliquez la raison du refus...'
        })
    )


class EmployeeProfileForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['first_name', 'last_name', 'email', 'phone', 'job_title', 'class_of_business', 'avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control'}),
            'class_of_business': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }


class EmployeeAdminForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Mot de passe", required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Laisser vide pour ne pas changer'}),
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe", required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Employee
        fields = [
            'username', 'first_name', 'last_name', 'email', 'employee_id',
            'job_title', 'department', 'class_of_business', 'phone',
            'line_manager', 'manager_level', 'date_hired',
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'employee_id': forms.TextInput(attrs={'class': 'form-control'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'class_of_business': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'line_manager': forms.Select(attrs={'class': 'form-select'}),
            'manager_level': forms.Select(attrs={'class': 'form-select'}),
            'date_hired': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def clean(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 or p2:
            if p1 != p2:
                raise ValidationError("Les mots de passe ne correspondent pas.")
            if len(p1) < 8:
                raise ValidationError("Le mot de passe doit contenir au moins 8 caractères.")
        return self.cleaned_data

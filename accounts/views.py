from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from .models import Employee, RegistrationRequest
from .forms import (
    EmailLoginForm, RegistrationForm,
    ApproveRegistrationForm, RejectRegistrationForm,
    EmployeeProfileForm, EmployeeAdminForm,
)


def send_html_email(subject, template, context, recipient):
    html_content = render_to_string(template, context)
    msg = EmailMultiAlternatives(
        subject=f"[SmartEval] {subject}",
        body=subject,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
    )
    msg.attach_alternative(html_content, "text/html")
    msg.send(fail_silently=False)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = EmailLoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get('next', 'dashboard'))
    else:
        form = EmailLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


def register_success(request):
    first_name = request.session.pop('reg_first_name', None)
    email = request.session.pop('reg_email', None)
    if not first_name:
        return redirect('register')
    return render(request, 'accounts/register_success.html', {
        'first_name': first_name,
        'email': email,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            reg = form.save(commit=False)
            reg.password_hash = make_password(form.cleaned_data['password1'])
            reg.save()

            # Email de confirmation au candidat
            try:
                send_html_email(
                    subject="Votre demande d'accès a bien été reçue",
                    template='emails/registration_pending.html',
                    context={
                        'first_name': reg.first_name,
                        'last_name': reg.last_name,
                        'email': reg.email,
                        'job_title': reg.job_title,
                        'department': reg.department,
                    },
                    recipient=reg.email,
                )
            except Exception:
                pass

            # Notifier les admins (email simple)
            admins = list(Employee.objects.filter(is_staff=True).values_list('email', flat=True))
            if admins:
                try:
                    send_html_email(
                        subject=f"Nouvelle demande d'accès — {reg.first_name} {reg.last_name}",
                        template='emails/registration_pending.html',
                        context={
                            'first_name': reg.first_name,
                            'last_name': reg.last_name,
                            'email': reg.email,
                            'job_title': reg.job_title,
                            'department': reg.department,
                        },
                        recipient=admins[0],
                    )
                except Exception:
                    pass

            request.session['reg_first_name'] = reg.first_name
            request.session['reg_email'] = reg.email
            return redirect('register_success')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = EmployeeProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('profile')
    else:
        form = EmployeeProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Mot de passe modifié avec succès.")
            return redirect('profile')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/change_password.html', {'form': form})


@login_required
def org_chart(request):
    top_level = Employee.objects.filter(line_manager__isnull=True, is_active=True)
    return render(request, 'accounts/org_chart.html', {'top_level_employees': top_level})


@staff_member_required
def employee_list(request):
    employees = Employee.objects.select_related('department', 'line_manager').all()
    return render(request, 'accounts/employee_list.html', {'employees': employees})


@staff_member_required
def employee_create(request):
    if request.method == 'POST':
        form = EmployeeAdminForm(request.POST)
        if form.is_valid():
            employee = form.save(commit=False)
            p1 = form.cleaned_data.get('password1')
            if p1:
                employee.set_password(p1)
            else:
                employee.set_unusable_password()
            employee.save()
            messages.success(request, f"Compte de {employee.get_full_name()} créé avec succès.")
            return redirect('employee_list')
    else:
        form = EmployeeAdminForm()
    return render(request, 'accounts/employee_form.html', {'form': form, 'action': 'Créer'})


@staff_member_required
def employee_edit(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeAdminForm(request.POST, instance=employee)
        if form.is_valid():
            emp = form.save(commit=False)
            p1 = form.cleaned_data.get('password1')
            if p1:
                emp.set_password(p1)
            emp.save()
            messages.success(request, f"Profil de {emp.get_full_name()} mis à jour.")
            return redirect('employee_list')
    else:
        form = EmployeeAdminForm(instance=employee)
    return render(request, 'accounts/employee_form.html', {
        'form': form, 'action': 'Modifier', 'employee': employee,
    })


# ── Gestion des demandes d'inscription ────────────────────────────────────────

@staff_member_required
def registration_requests(request):
    pending = RegistrationRequest.objects.filter(status='pending').order_by('-created_at')
    approved = RegistrationRequest.objects.filter(status='approved').order_by('-reviewed_at')[:10]
    rejected = RegistrationRequest.objects.filter(status='rejected').order_by('-reviewed_at')[:10]
    return render(request, 'accounts/registration_requests.html', {
        'pending': pending,
        'approved': approved,
        'rejected': rejected,
        'pending_count': pending.count(),
    })


@staff_member_required
def approve_registration(request, pk):
    reg = get_object_or_404(RegistrationRequest, pk=pk, status='pending')
    if request.method == 'POST':
        form = ApproveRegistrationForm(request.POST, instance=reg)
        if form.is_valid():
            # Créer le compte employé
            username = reg.email.split('@')[0].replace('.', '_').lower()
            base_username = username
            counter = 1
            while Employee.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            employee = Employee.objects.create(
                username=username,
                first_name=reg.first_name,
                last_name=reg.last_name,
                email=reg.email,
                phone=reg.phone,
                job_title=reg.job_title,
                department=reg.department,
                manager_level=form.cleaned_data['assigned_level'],
                line_manager=form.cleaned_data['assigned_manager'],
                is_active=True,
                password=reg.password_hash,
            )

            reg.status = 'approved'
            reg.reviewed_by = request.user
            reg.reviewed_at = timezone.now()
            reg.assigned_level = form.cleaned_data['assigned_level']
            reg.assigned_manager = form.cleaned_data['assigned_manager']
            reg.save()

            try:
                send_html_email(
                    subject="Votre compte SmartEval est activé 🎉",
                    template='emails/registration_approved.html',
                    context={
                        'first_name': reg.first_name,
                        'last_name': reg.last_name,
                        'email': reg.email,
                        'level': employee.get_manager_level_display(),
                        'manager': str(employee.line_manager) if employee.line_manager else 'Non assigné',
                        'site_url': settings.SITE_URL,
                    },
                    recipient=reg.email,
                )
                messages.success(request, f"Compte de {reg.first_name} {reg.last_name} approuvé. Un email lui a été envoyé.")
            except Exception as e:
                messages.warning(request, f"Compte créé mais l'email n'a pas pu être envoyé : {e}")

            return redirect('registration_requests')
    else:
        form = ApproveRegistrationForm(instance=reg)
    return render(request, 'accounts/approve_registration.html', {'reg': reg, 'form': form})


@staff_member_required
def reject_registration(request, pk):
    reg = get_object_or_404(RegistrationRequest, pk=pk, status='pending')
    if request.method == 'POST':
        form = RejectRegistrationForm(request.POST)
        if form.is_valid():
            reg.status = 'rejected'
            reg.rejection_reason = form.cleaned_data['reason']
            reg.reviewed_by = request.user
            reg.reviewed_at = timezone.now()
            reg.save()

            try:
                send_html_email(
                    subject="Votre demande d'accès SmartEval",
                    template='emails/registration_rejected.html',
                    context={
                        'first_name': reg.first_name,
                        'reason': form.cleaned_data['reason'],
                    },
                    recipient=reg.email,
                )
            except Exception:
                pass

            messages.success(request, f"Demande de {reg.first_name} {reg.last_name} refusée. L'intéressé a été notifié.")
            return redirect('registration_requests')
    else:
        form = RejectRegistrationForm()
    return render(request, 'accounts/reject_registration.html', {'reg': reg, 'form': form})

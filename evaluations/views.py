from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse

from .models import Evaluation, Goal, Notification
from .forms import (
    EvaluationForm, EvaluationManagerForm, GoalFormSet,
    BusinessTargetFormSet, LearningPlanFormSet, ApprovalForm,
)
from .services import submit_evaluation, process_approval


@login_required
def dashboard(request):
    user = request.user

    my_evals = Evaluation.objects.filter(employee=user).order_by('-evaluation_year')

    pending_approval = Evaluation.objects.filter(
        Q(status=Evaluation.Status.SUBMITTED, employee__line_manager=user) |
        Q(status=Evaluation.Status.REVIEWED_N1, employee__line_manager__line_manager=user) |
        Q(status=Evaluation.Status.REVIEWED_N2, employee__line_manager__line_manager__line_manager=user)
    ).select_related('employee').distinct()

    notifications = Notification.objects.filter(
        recipient=user, is_read=False
    ).order_by('-created_at')[:5]

    context = {
        'my_evaluations': my_evals,
        'pending_approvals': pending_approval,
        'notifications': notifications,
    }
    return render(request, 'evaluations/dashboard.html', context)


@login_required
def evaluation_list(request):
    user = request.user
    evaluations = Evaluation.objects.filter(employee=user).order_by('-evaluation_year')
    return render(request, 'evaluations/evaluation_list.html', {'evaluations': evaluations})


@login_required
def evaluation_create(request):
    user = request.user
    if request.method == 'POST':
        form = EvaluationForm(request.POST)
        if form.is_valid():
            evaluation = form.save(commit=False)
            evaluation.employee = user
            evaluation.save()
            messages.success(request, "Évaluation créée. Ajoutez maintenant vos objectifs.")
            return redirect('evaluation_edit', pk=evaluation.pk)
    else:
        form = EvaluationForm(initial={
            'evaluation_year': timezone.now().year,
            'period_start': f"{timezone.now().year}-01-01",
            'period_end': f"{timezone.now().year}-12-31",
        })
    return render(request, 'evaluations/evaluation_form.html', {'form': form, 'action': 'Créer'})


@login_required
def evaluation_edit(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk, employee=request.user)
    if evaluation.status not in (Evaluation.Status.DRAFT,):
        messages.warning(request, "Cette évaluation n'est plus modifiable.")
        return redirect('evaluation_detail', pk=pk)

    if request.method == 'POST':
        form = EvaluationForm(request.POST, instance=evaluation)
        goal_formset = GoalFormSet(request.POST, instance=evaluation, prefix='goals')
        target_formset = BusinessTargetFormSet(request.POST, instance=evaluation, prefix='targets')
        learning_formset = LearningPlanFormSet(request.POST, instance=evaluation, prefix='learning')

        if form.is_valid() and goal_formset.is_valid() and target_formset.is_valid() and learning_formset.is_valid():
            form.save()
            goal_formset.save()
            target_formset.save()
            learning_formset.save()
            messages.success(request, "Évaluation sauvegardée.")
            return redirect('evaluation_detail', pk=pk)
    else:
        form = EvaluationForm(instance=evaluation)
        goal_formset = GoalFormSet(instance=evaluation, prefix='goals')
        target_formset = BusinessTargetFormSet(instance=evaluation, prefix='targets')
        learning_formset = LearningPlanFormSet(instance=evaluation, prefix='learning')

    return render(request, 'evaluations/evaluation_edit.html', {
        'evaluation': evaluation,
        'form': form,
        'goal_formset': goal_formset,
        'target_formset': target_formset,
        'learning_formset': learning_formset,
    })


@login_required
def evaluation_detail(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk)
    user = request.user

    is_owner = evaluation.employee == user
    hierarchy = evaluation.employee.get_hierarchy_chain()
    is_manager = user in hierarchy

    if not (is_owner or is_manager or user.is_staff):
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')

    can_approve = (
        is_manager and
        evaluation.status not in (Evaluation.Status.DRAFT, Evaluation.Status.APPROVED, Evaluation.Status.REJECTED)
    )

    approval_form = ApprovalForm() if can_approve else None

    context = {
        'evaluation': evaluation,
        'goals_by_category': _group_goals_by_category(evaluation),
        'is_owner': is_owner,
        'is_manager': is_manager,
        'can_approve': can_approve,
        'approval_form': approval_form,
        'approvals': evaluation.approvals.all(),
    }
    return render(request, 'evaluations/evaluation_detail.html', context)


@login_required
def evaluation_submit(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk, employee=request.user)
    if not evaluation.can_be_submitted():
        messages.error(request, "Cette évaluation ne peut pas être soumise (vérifiez qu'elle contient des objectifs).")
        return redirect('evaluation_detail', pk=pk)

    if request.method == 'POST':
        submit_evaluation(evaluation, request.user)
        messages.success(request, "Évaluation soumise pour validation. Votre manager a été notifié.")
    return redirect('evaluation_detail', pk=pk)


@login_required
def evaluation_approve(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk)
    user = request.user

    hierarchy = evaluation.employee.get_hierarchy_chain()
    if user not in hierarchy and not user.is_staff:
        messages.error(request, "Vous n'êtes pas autorisé à valider cette évaluation.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = ApprovalForm(request.POST)
        if form.is_valid():
            decision = form.cleaned_data['decision']
            comment = form.cleaned_data['comment']
            process_approval(evaluation, user, decision, comment)
            messages.success(request, f"Décision enregistrée : {decision}.")
            return redirect('evaluation_detail', pk=pk)

    messages.error(request, "Erreur lors de la validation.")
    return redirect('evaluation_detail', pk=pk)


@login_required
def manager_evaluation_edit(request, pk):
    evaluation = get_object_or_404(Evaluation, pk=pk)
    user = request.user
    hierarchy = evaluation.employee.get_hierarchy_chain()
    if user not in hierarchy and not user.is_staff:
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = EvaluationManagerForm(request.POST, instance=evaluation)
        if form.is_valid():
            form.save()
            messages.success(request, "Commentaires manager sauvegardés.")
            return redirect('evaluation_detail', pk=pk)
    else:
        form = EvaluationManagerForm(instance=evaluation)

    return render(request, 'evaluations/manager_edit.html', {
        'evaluation': evaluation,
        'form': form,
    })


@login_required
def team_evaluations(request):
    user = request.user
    subordinates = user.get_subordinates_recursive()
    evaluations = Evaluation.objects.filter(
        employee__in=subordinates
    ).select_related('employee').order_by('-evaluation_year', 'employee__last_name')

    return render(request, 'evaluations/team_evaluations.html', {
        'evaluations': evaluations,
        'team_size': len(subordinates),
    })


@login_required
def notifications_list(request):
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return render(request, 'evaluations/notifications.html', {'notifications': notifications})


@login_required
def mark_notifications_read(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'status': 'ok'})


def _group_goals_by_category(evaluation):
    result = {}
    for goal in evaluation.goals.all():
        cat = goal.get_category_display()
        if cat not in result:
            result[cat] = {'goals': [], 'color': goal.get_category_color(), 'icon': goal.get_category_icon()}
        result[cat]['goals'].append(goal)
    return result

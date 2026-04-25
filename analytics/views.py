from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Q
from django.http import JsonResponse

from evaluations.models import Evaluation, Goal
from accounts.models import Employee, Department


@login_required
def analytics_dashboard(request):
    user = request.user

    total_evals = Evaluation.objects.count() if user.is_staff else \
        Evaluation.objects.filter(
            Q(employee=user) | Q(employee__in=user.get_subordinates_recursive())
        ).count()

    status_data = Evaluation.objects.values('status').annotate(count=Count('id'))
    rating_data = Evaluation.objects.exclude(overall_rating='').values('overall_rating').annotate(count=Count('id'))

    goals_by_cat = Goal.objects.values('category').annotate(
        total=Count('id'),
        avg_score=Avg('achievement_score')
    )

    dept_data = []
    for dept in Department.objects.all():
        evals = Evaluation.objects.filter(employee__department=dept)
        approved = evals.filter(status=Evaluation.Status.APPROVED).count()
        total = evals.count()
        dept_data.append({
            'name': dept.name,
            'total': total,
            'approved': approved,
            'rate': round((approved / total * 100) if total > 0 else 0),
        })

    context = {
        'total_evaluations': total_evals,
        'status_data': list(status_data),
        'rating_data': list(rating_data),
        'goals_by_category': list(goals_by_cat),
        'department_data': dept_data,
        'approved_count': Evaluation.objects.filter(status=Evaluation.Status.APPROVED).count(),
        'pending_count': Evaluation.objects.filter(
            status__in=[Evaluation.Status.SUBMITTED, Evaluation.Status.REVIEWED_N1, Evaluation.Status.REVIEWED_N2]
        ).count(),
    }
    return render(request, 'analytics/dashboard.html', context)


@login_required
def chart_status_json(request):
    data = Evaluation.objects.values('status').annotate(count=Count('id'))
    labels = [d['status'] for d in data]
    counts = [d['count'] for d in data]
    return JsonResponse({'labels': labels, 'data': counts})


@login_required
def chart_rating_json(request):
    data = Evaluation.objects.exclude(overall_rating='').values('overall_rating').annotate(count=Count('id'))
    labels = [d['overall_rating'] for d in data]
    counts = [d['count'] for d in data]
    return JsonResponse({'labels': labels, 'data': counts})

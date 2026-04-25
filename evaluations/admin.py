from django.contrib import admin
from .models import Evaluation, Goal, BusinessTarget, LearningPlan, EvaluationApproval, Notification


class GoalInline(admin.TabularInline):
    model = Goal
    extra = 0
    fields = ['category', 'description', 'weight', 'achievement_score', 'final_status']


class BusinessTargetInline(admin.TabularInline):
    model = BusinessTarget
    extra = 0
    fields = ['name', 'target_value', 'actual_value', 'unit']


class LearningPlanInline(admin.TabularInline):
    model = LearningPlan
    extra = 0
    fields = ['requirement', 'target_date', 'status']


class ApprovalInline(admin.TabularInline):
    model = EvaluationApproval
    extra = 0
    readonly_fields = ['approver', 'level', 'decision', 'comment', 'decided_at']
    can_delete = False


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'evaluation_year', 'status', 'overall_rating',
        'goal_count', 'created_at'
    ]
    list_filter = ['status', 'overall_rating', 'evaluation_year']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__email']
    readonly_fields = ['created_at', 'updated_at', 'submitted_at']
    inlines = [BusinessTargetInline, GoalInline, LearningPlanInline, ApprovalInline]
    list_select_related = ['employee']

    def goal_count(self, obj):
        return obj.goals.count()
    goal_count.short_description = "Objectifs"


@admin.register(EvaluationApproval)
class EvaluationApprovalAdmin(admin.ModelAdmin):
    list_display = ['evaluation', 'approver', 'level', 'decision', 'decided_at']
    list_filter = ['decision', 'level']
    readonly_fields = ['decided_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'title', 'notif_type', 'is_read', 'created_at']
    list_filter = ['notif_type', 'is_read']
    search_fields = ['recipient__first_name', 'recipient__last_name', 'title']

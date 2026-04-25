from django import forms
from django.forms import inlineformset_factory
from .models import Evaluation, Goal, BusinessTarget, LearningPlan, EvaluationApproval


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ['evaluation_year', 'period_start', 'period_end', 'employee_comments']
        widgets = {
            'evaluation_year': forms.NumberInput(attrs={'class': 'form-control'}),
            'period_start': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'period_end': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'employee_comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class EvaluationManagerForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ['overall_rating', 'manager_comments', 'overall_summary']
        widgets = {
            'overall_rating': forms.Select(attrs={'class': 'form-select'}),
            'manager_comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'overall_summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
        }


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = [
            'category', 'description', 'measurement', 'target_value',
            'weight', 'progress_q1', 'progress_q2', 'progress_q3',
            'final_status', 'achievement_score',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'measurement': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'target_value': forms.TextInput(attrs={'class': 'form-control'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 100}),
            'progress_q1': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'progress_q2': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'progress_q3': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'final_status': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'achievement_score': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
        }


GoalFormSet = inlineformset_factory(
    Evaluation, Goal,
    form=GoalForm,
    extra=1,
    can_delete=True,
)


UNIT_CHOICES = [
    ('', '— Sélectionner —'),
    # Pourcentage
    ('%', '%'),
    # Financier
    ('$', '$ (Dollar)'),
    ('€', '€ (Euro)'),
    ('FCFA', 'FCFA'),
    ('M$', 'M$ (Million $)'),
    ('M€', 'M€ (Million €)'),
    ('MFCFA', 'MFCFA (Million FCFA)'),
    # Volume / Logistique
    ('$/m3', '$/m3'),
    ('€/m3', '€/m3'),
    ('m3', 'm3'),
    ('tonnes', 'Tonnes'),
    ('Kg', 'Kg'),
    # Sécurité / HSSE
    ('incidents', 'Incidents'),
    ('accidents', 'Accidents'),
    ('jours', 'Jours'),
    # Personnes
    ('personnes', 'Personnes'),
    ('équipes', 'Équipes'),
    # Score / Index
    ('pts', 'Points'),
    ('score', 'Score'),
    # Autre
    ('autre', 'Autre'),
]


class BusinessTargetForm(forms.ModelForm):
    unit = forms.ChoiceField(
        choices=UNIT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=False,
    )

    class Meta:
        model = BusinessTarget
        fields = ['name', 'target_value', 'actual_value', 'unit']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'target_value': forms.TextInput(attrs={'class': 'form-control'}),
            'actual_value': forms.TextInput(attrs={'class': 'form-control'}),
        }


BusinessTargetFormSet = inlineformset_factory(
    Evaluation, BusinessTarget,
    form=BusinessTargetForm,
    extra=1,
    can_delete=True,
)


class LearningPlanForm(forms.ModelForm):
    class Meta:
        model = LearningPlan
        fields = ['requirement', 'source', 'target_date', 'status', 'completion_notes']
        widgets = {
            'requirement': forms.TextInput(attrs={'class': 'form-control'}),
            'source': forms.TextInput(attrs={'class': 'form-control'}),
            'target_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'completion_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


LearningPlanFormSet = inlineformset_factory(
    Evaluation, LearningPlan,
    form=LearningPlanForm,
    extra=1,
    can_delete=True,
)


class ApprovalForm(forms.ModelForm):
    class Meta:
        model = EvaluationApproval
        fields = ['decision', 'comment']
        widgets = {
            'decision': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 4,
                                             'placeholder': 'Votre commentaire (obligatoire en cas de refus)...'}),
        }

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Evaluation(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Brouillon'
        SUBMITTED = 'submitted', 'Soumis (en attente N-1)'
        REVIEWED_N1 = 'reviewed_n1', 'Validé N-1 (en attente N-2)'
        REVIEWED_N2 = 'reviewed_n2', 'Validé N-2 (en attente N-3)'
        APPROVED = 'approved', 'Approuvé'
        REJECTED = 'rejected', 'Refusé'

    class Rating(models.TextChoices):
        EXCEPTIONAL = 'exceptional', 'Exceptionnel'
        EXCEEDS = 'exceeds', 'Dépasse les attentes'
        MEETS = 'meets', 'Atteint les attentes'
        PARTIAL = 'partial', 'Partiellement atteint'
        BELOW = 'below', 'En dessous des attentes'

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='evaluations', verbose_name="Employé"
    )
    evaluation_year = models.PositiveIntegerField(
        default=timezone.now().year, verbose_name="Année d'évaluation"
    )
    period_start = models.DateField(verbose_name="Début de période")
    period_end = models.DateField(verbose_name="Fin de période")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT,
        verbose_name="Statut"
    )
    overall_rating = models.CharField(
        max_length=20, choices=Rating.choices, blank=True,
        verbose_name="Note globale"
    )
    employee_comments = models.TextField(blank=True, verbose_name="Commentaires de l'employé")
    manager_comments = models.TextField(blank=True, verbose_name="Commentaires du manager")
    overall_summary = models.TextField(blank=True, verbose_name="Résumé global de la performance")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Évaluation"
        verbose_name_plural = "Évaluations"
        unique_together = ['employee', 'evaluation_year']
        ordering = ['-evaluation_year', 'employee__last_name']

    def __str__(self):
        return f"Évaluation {self.employee} - {self.evaluation_year}"

    def get_completion_percentage(self):
        """
        Calcul réel basé sur 4 sections pondérées :
          - Informations générales   → 10 pts
          - Indicateurs business     → 15 pts
          - Objectifs SMART          → 60 pts
          - Plan de développement    → 15 pts
        """
        score = 0

        # ── 1. Infos générales (10 pts) ─────────────────────────────
        # period_start + period_end obligatoires (déjà remplis à la création)
        # +5 si commentaires employé renseignés
        score += 5  # période toujours remplie
        if self.employee_comments and self.employee_comments.strip():
            score += 5

        # ── 2. Indicateurs business (15 pts) ────────────────────────
        targets = list(self.business_targets.all())
        if targets:
            target_score = 0
            for t in targets:
                # 1 pt si nom rempli, 1 pt cible, 1 pt réalisé
                if t.name:
                    target_score += 1
                if t.target_value:
                    target_score += 1
                if t.actual_value:
                    target_score += 1
            max_target = len(targets) * 3
            score += round((target_score / max_target) * 15)

        # ── 3. Objectifs SMART (60 pts) ──────────────────────────────
        goals = list(self.goals.all())
        if goals:
            goal_score = 0
            for g in goals:
                pts = 0
                # Description + mesure = base obligatoire (2 pts)
                if g.description:
                    pts += 1
                if g.measurement:
                    pts += 1
                # Suivi trimestriel (3 pts)
                if g.progress_q1:
                    pts += 1
                if g.progress_q2:
                    pts += 1
                if g.progress_q3:
                    pts += 1
                # Résultat final (2 pts)
                if g.final_status:
                    pts += 2
                # Score de réalisation (2 pts)
                if g.achievement_score is not None:
                    pts += 2
                goal_score += pts  # max 9 pts par objectif

            max_goal = len(goals) * 9
            score += round((goal_score / max_goal) * 60)

        # ── 4. Plan de développement (15 pts) ───────────────────────
        plans = list(self.learning_plans.all())
        if plans:
            plan_score = 0
            for p in plans:
                if p.requirement:
                    plan_score += 1
                if p.target_date:
                    plan_score += 1
                if p.status != 'planned':
                    plan_score += 1
            max_plan = len(plans) * 3
            score += round((plan_score / max_plan) * 15)

        return min(score, 100)

    def get_completion_detail(self):
        """Retourne le détail par section pour l'affichage."""
        goals = self.goals.count()
        targets = self.business_targets.count()
        plans = self.learning_plans.count()
        goals_with_final = self.goals.exclude(final_status='').count()
        goals_with_progress = self.goals.exclude(progress_q1='').count()
        return {
            'has_comments': bool(self.employee_comments),
            'targets_count': targets,
            'goals_count': goals,
            'goals_with_progress': goals_with_progress,
            'goals_with_final': goals_with_final,
            'plans_count': plans,
        }

    def can_be_submitted(self):
        return self.status == self.Status.DRAFT and self.goals.exists()

    def get_status_display_class(self):
        mapping = {
            'draft': 'secondary',
            'submitted': 'warning',
            'reviewed_n1': 'info',
            'reviewed_n2': 'primary',
            'approved': 'success',
            'rejected': 'danger',
        }
        return mapping.get(self.status, 'secondary')


class BusinessTarget(models.Model):
    evaluation = models.ForeignKey(
        Evaluation, on_delete=models.CASCADE,
        related_name='business_targets', verbose_name="Évaluation"
    )
    name = models.CharField(max_length=300, verbose_name="Indicateur")
    target_value = models.CharField(max_length=200, verbose_name="Cible", blank=True)
    actual_value = models.CharField(max_length=200, verbose_name="Réalisé", blank=True)
    unit = models.CharField(max_length=50, blank=True, verbose_name="Unité")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "Indicateur business"
        verbose_name_plural = "Indicateurs business"
        ordering = ['order']

    def __str__(self):
        return f"{self.name} ({self.evaluation})"


class Goal(models.Model):
    class Category(models.TextChoices):
        CUSTOMER = 'customer', 'Client'
        HSSE = 'hsse', 'HSSE (Santé, Sécurité, Environnement)'
        OPERATIONAL = 'operational', 'Excellence Opérationnelle'
        PORTFOLIO = 'portfolio', 'Portfolio & Développement durable'
        PEOPLE = 'people', 'Personnes & Développement'
        OTHER = 'other', 'Autre'

    evaluation = models.ForeignKey(
        Evaluation, on_delete=models.CASCADE,
        related_name='goals', verbose_name="Évaluation"
    )
    category = models.CharField(
        max_length=20, choices=Category.choices,
        verbose_name="Catégorie"
    )
    description = models.TextField(verbose_name="Description de l'objectif (SMART)")
    measurement = models.TextField(verbose_name="Indicateur de mesure")
    target_value = models.CharField(max_length=200, blank=True, verbose_name="Valeur cible")
    weight = models.PositiveSmallIntegerField(
        default=20, validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name="Poids (%)"
    )

    # Suivi trimestriel
    progress_q1 = models.TextField(blank=True, verbose_name="Avancement T1")
    progress_q2 = models.TextField(blank=True, verbose_name="Avancement T2")
    progress_q3 = models.TextField(blank=True, verbose_name="Avancement T3")
    final_status = models.TextField(blank=True, verbose_name="Résultat final")

    achievement_score = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Score de réalisation (%)"
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "Objectif"
        verbose_name_plural = "Objectifs"
        ordering = ['category', 'order']

    def __str__(self):
        return f"[{self.get_category_display()}] {self.description[:60]}"

    def get_category_icon(self):
        icons = {
            'customer': 'bi-people',
            'hsse': 'bi-shield-check',
            'operational': 'bi-gear',
            'portfolio': 'bi-briefcase',
            'people': 'bi-person-badge',
            'other': 'bi-star',
        }
        return icons.get(self.category, 'bi-circle')

    def get_category_color(self):
        colors = {
            'customer': 'primary',
            'hsse': 'danger',
            'operational': 'warning',
            'portfolio': 'info',
            'people': 'success',
            'other': 'secondary',
        }
        return colors.get(self.category, 'secondary')


class LearningPlan(models.Model):
    class Status(models.TextChoices):
        PLANNED = 'planned', 'Planifié'
        IN_PROGRESS = 'in_progress', 'En cours'
        COMPLETED = 'completed', 'Réalisé'
        CANCELLED = 'cancelled', 'Annulé'

    evaluation = models.ForeignKey(
        Evaluation, on_delete=models.CASCADE,
        related_name='learning_plans', verbose_name="Évaluation"
    )
    requirement = models.CharField(max_length=300, verbose_name="Besoin de formation")
    source = models.CharField(
        max_length=200, blank=True,
        verbose_name="Source (IDP, évaluation compétences...)"
    )
    target_date = models.DateField(null=True, blank=True, verbose_name="Date cible")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PLANNED,
        verbose_name="Statut"
    )
    completion_notes = models.TextField(blank=True, verbose_name="Notes de réalisation")

    class Meta:
        verbose_name = "Plan de développement"
        verbose_name_plural = "Plans de développement"

    def __str__(self):
        return self.requirement


class EvaluationApproval(models.Model):
    class Decision(models.TextChoices):
        APPROVED = 'approved', 'Approuvé'
        REJECTED = 'rejected', 'Refusé'
        NEEDS_REVISION = 'needs_revision', 'Demande de révision'

    evaluation = models.ForeignKey(
        Evaluation, on_delete=models.CASCADE,
        related_name='approvals', verbose_name="Évaluation"
    )
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='approval_actions', verbose_name="Approbateur"
    )
    level = models.CharField(
        max_length=10,
        choices=[('N-1', 'N-1'), ('N-2', 'N-2'), ('N-3', 'N-3')],
        verbose_name="Niveau hiérarchique"
    )
    decision = models.CharField(
        max_length=20, choices=Decision.choices,
        verbose_name="Décision"
    )
    comment = models.TextField(blank=True, verbose_name="Commentaire")
    decided_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Approbation"
        verbose_name_plural = "Approbations"
        ordering = ['decided_at']

    def __str__(self):
        return f"{self.level} - {self.decision} par {self.approver} ({self.decided_at.date()})"


class Notification(models.Model):
    class NotifType(models.TextChoices):
        SUBMISSION = 'submission', 'Soumission d\'évaluation'
        APPROVAL = 'approval', 'Approbation'
        REJECTION = 'rejection', 'Refus'
        REMINDER = 'reminder', 'Rappel'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='notifications'
    )
    evaluation = models.ForeignKey(
        Evaluation, on_delete=models.CASCADE,
        related_name='notifications', null=True, blank=True
    )
    notif_type = models.CharField(max_length=20, choices=NotifType.choices)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notification"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} → {self.recipient}"

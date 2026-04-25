from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from .models import Evaluation, EvaluationApproval, Notification


def notify_user(recipient, evaluation, notif_type, title, message):
    Notification.objects.create(
        recipient=recipient,
        evaluation=evaluation,
        notif_type=notif_type,
        title=title,
        message=message,
    )
    try:
        send_mail(
            subject=f"[SmartEval] {title}",
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient.email],
            fail_silently=True,
        )
    except Exception:
        pass


def submit_evaluation(evaluation, employee):
    evaluation.status = Evaluation.Status.SUBMITTED
    evaluation.submitted_at = timezone.now()
    evaluation.save()

    manager = employee.line_manager
    if manager:
        notify_user(
            recipient=manager,
            evaluation=evaluation,
            notif_type=Notification.NotifType.SUBMISSION,
            title=f"Nouvelle évaluation à valider — {employee.get_full_name()}",
            message=(
                f"Bonjour {manager.get_full_name()},\n\n"
                f"{employee.get_full_name()} a soumis son évaluation {evaluation.evaluation_year} "
                f"pour votre validation (N-1).\n\n"
                f"Merci de vous connecter à SmartEval pour la traiter."
            ),
        )


def process_approval(evaluation, approver, decision, comment):
    level_map = {
        Evaluation.Status.SUBMITTED: 'N-1',
        Evaluation.Status.REVIEWED_N1: 'N-2',
        Evaluation.Status.REVIEWED_N2: 'N-3',
    }
    current_level = level_map.get(evaluation.status, 'N-1')

    EvaluationApproval.objects.create(
        evaluation=evaluation,
        approver=approver,
        level=current_level,
        decision=decision,
        comment=comment,
    )

    employee = evaluation.employee

    if decision == EvaluationApproval.Decision.APPROVED:
        next_status_map = {
            Evaluation.Status.SUBMITTED: Evaluation.Status.REVIEWED_N1,
            Evaluation.Status.REVIEWED_N1: Evaluation.Status.REVIEWED_N2,
            Evaluation.Status.REVIEWED_N2: Evaluation.Status.APPROVED,
        }
        new_status = next_status_map.get(evaluation.status)
        if new_status:
            evaluation.status = new_status
            evaluation.save()

        if new_status == Evaluation.Status.APPROVED:
            notify_user(
                recipient=employee,
                evaluation=evaluation,
                notif_type=Notification.NotifType.APPROVAL,
                title="Votre évaluation a été approuvée",
                message=(
                    f"Bonjour {employee.get_full_name()},\n\n"
                    f"Votre évaluation {evaluation.evaluation_year} a été entièrement approuvée.\n"
                    f"Commentaire final : {comment or 'Aucun commentaire.'}"
                ),
            )
        else:
            next_manager = approver.line_manager
            if next_manager:
                notify_user(
                    recipient=next_manager,
                    evaluation=evaluation,
                    notif_type=Notification.NotifType.SUBMISSION,
                    title=f"Évaluation à valider ({current_level} approuvé) — {employee.get_full_name()}",
                    message=(
                        f"Bonjour {next_manager.get_full_name()},\n\n"
                        f"L'évaluation {evaluation.evaluation_year} de {employee.get_full_name()} "
                        f"vient d'être validée au niveau {current_level}.\n"
                        f"Merci de procéder à votre validation."
                    ),
                )

    elif decision in (EvaluationApproval.Decision.REJECTED, EvaluationApproval.Decision.NEEDS_REVISION):
        evaluation.status = Evaluation.Status.DRAFT
        evaluation.save()
        notify_user(
            recipient=employee,
            evaluation=evaluation,
            notif_type=Notification.NotifType.REJECTION,
            title="Votre évaluation nécessite des modifications",
            message=(
                f"Bonjour {employee.get_full_name()},\n\n"
                f"Votre évaluation {evaluation.evaluation_year} a été retournée par {approver.get_full_name()} "
                f"({current_level}) avec la décision : {decision}.\n\n"
                f"Commentaire : {comment or 'Aucun commentaire.'}\n\n"
                f"Merci de la corriger et de la resoumettre."
            ),
        )

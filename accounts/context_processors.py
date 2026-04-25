from evaluations.models import Notification
from .models import RegistrationRequest


def global_context(request):
    if not request.user.is_authenticated:
        return {}

    unread_count = Notification.objects.filter(
        recipient=request.user, is_read=False
    ).count()

    pending_registrations_count = 0
    if request.user.is_staff:
        pending_registrations_count = RegistrationRequest.objects.filter(status='pending').count()

    return {
        'unread_count': unread_count,
        'pending_registrations_count': pending_registrations_count,
    }

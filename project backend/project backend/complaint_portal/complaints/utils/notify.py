from complaints.models import UserDevice
from .fcm import send_push


def notify_citizen(complaint, title, message):
    tokens = UserDevice.objects.filter(
        user=complaint.citizen
    ).values_list('fcm_token', flat=True)

    send_push(tokens, title, message)

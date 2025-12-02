# dashboard/tasks.py
from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from evenements.models import Event
from django.utils import timezone

@shared_task
def send_event_reminder_emails():
    """
    Tâche Celery pour envoyer des emails de rappel pour les événements de demain.
    """
    tomorrow = timezone.now() + timezone.timedelta(days=1)
    events = Event.objects.filter(
        date__year=tomorrow.year,
        date__month=tomorrow.month,
        date__day=tomorrow.day,
        status=Event.STATUS_APPROVED
    )
    for event in events:
        for participant in event.participants.all():
            subject = f"Rappel : {event.titre} demain !"
            message = render_to_string('emails/event_reminder.html', {
                'event': event,
                'user': participant,
            })
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [participant.email],
                html_message=message,
            )

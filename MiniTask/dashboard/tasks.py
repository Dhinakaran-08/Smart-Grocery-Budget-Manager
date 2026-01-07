from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def send_new_list_email(head_email, user_name, list_name):
    subject = f"New Shopping List Created by {user_name}"
    message = f"{user_name} has created a new shopping list: {list_name}."
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [head_email],
        fail_silently=False,
    )
    return f"Email sent to {head_email} about {list_name}"
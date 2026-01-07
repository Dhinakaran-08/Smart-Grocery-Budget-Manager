from django.db.models.signals import post_save
from django.dispatch import receiver
from .tasks import send_new_list_email
from shopping.models import ShoppingList

@receiver(post_save, sender=ShoppingList)
def notify_head_on_new_list(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        head = user.family_group.members.filter(role="head").first()
        if head:
            send_new_list_email.delay(head.email, user.full_name, instance.name)
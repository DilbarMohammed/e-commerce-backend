from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Membership, Wallet


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_member_wallet(sender, instance, created, **kwargs):
    if created:
        Membership.objects.get_or_create(user=instance)
        Wallet.objects.get_or_create(user=instance)


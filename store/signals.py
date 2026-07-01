from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models.customer import Customer


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_customer_profile(sender, instance, created, **kwargs):
    """
    Whenever a new User is created (including via signup or admin),
    automatically create a matching Customer profile.
    """
    if created:
        Customer.objects.get_or_create(user=instance)

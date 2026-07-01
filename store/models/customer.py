# store/models/customer.py

from django.conf import settings
from django.db import models


class Customer(models.Model):
    """
    Customer profile, one-to-one with Django's built-in User model.
    Authentication (username, email, password hashing, sessions) is handled
    entirely by django.contrib.auth - this model only stores store-specific
    profile data.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_profile'
    )

    phone = models.CharField(max_length=15, blank=True, default='')

    @property
    def first_name(self):
        return self.user.first_name

    @property
    def last_name(self):
        return self.user.last_name

    @property
    def email(self):
        return self.user.email

    def __str__(self):
        return self.user.get_username()

    @staticmethod
    def get_customer_by_user(user):
        try:
            return Customer.objects.get(user=user)
        except Customer.DoesNotExist:
            return None
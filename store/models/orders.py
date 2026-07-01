# store/models/orders.py

from django.conf import settings
from django.db import models
from .products import Products


class Order(models.Model):

    product = models.ForeignKey(
        Products,
        on_delete=models.CASCADE
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    quantity = models.PositiveIntegerField(default=1)
    price = models.IntegerField(help_text='Unit price at time of purchase')

    address = models.CharField(
        max_length=255,
        default='',
        blank=True
    )

    phone = models.CharField(
        max_length=20,
        default='',
        blank=True
    )

    date = models.DateField(auto_now_add=True)

    status = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date', '-id']

    def __str__(self):
        return f"Order #{self.id} - {self.product.name} x {self.quantity}"

    @property
    def total(self):
        return self.price * self.quantity

    def placeOrder(self):
        self.save()

    @staticmethod
    def get_orders_by_customer(user):
        return Order.objects.filter(customer=user).order_by('-date')
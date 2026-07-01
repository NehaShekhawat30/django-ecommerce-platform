# store/models/products.py

from django.db import models
from .category import Category

class Products(models.Model):
    name = models.CharField(max_length=60)
    price = models.IntegerField(default=0)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        default=1
    )
    description = models.CharField(
        max_length=500,
        default='',
        blank=True,
        null=True
    )
    image = models.ImageField(
        upload_to='uploads/products/',
        blank=True,
        null=True
    )
    stock = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.name

    def in_stock(self):
        return self.stock > 0

    @staticmethod
    def get_products_by_id(ids):
        return Products.objects.filter(id__in=ids)

    @staticmethod
    def get_all_products():
        return Products.objects.all()

    @staticmethod
    def get_all_products_by_categoryid(category_id):
        if category_id:
            return Products.objects.filter(
                category=category_id
            )
        return Products.objects.all()

    @staticmethod
    def search(query):
        if not query:
            return Products.objects.all()
        return Products.objects.filter(
            models.Q(name__icontains=query) |
            models.Q(description__icontains=query)
        )
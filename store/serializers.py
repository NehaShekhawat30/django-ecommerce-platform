from rest_framework import serializers

from store.models.category import Category
from store.models.products import Products
from store.models.orders import Order


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    in_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Products
        fields = [
            'id', 'name', 'price', 'category', 'category_name',
            'description', 'image', 'stock', 'in_stock',
        ]


class OrderSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    total = serializers.IntegerField(read_only=True)
    customer = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'product', 'product_name', 'customer', 'quantity',
            'price', 'total', 'address', 'phone', 'date', 'status',
        ]
        read_only_fields = ['price', 'date', 'status']

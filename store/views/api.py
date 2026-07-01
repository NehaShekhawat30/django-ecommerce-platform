from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from store.models.category import Category
from store.models.products import Products
from store.models.orders import Order
from store.serializers import (
    CategorySerializer,
    ProductSerializer,
    OrderSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only: list and retrieve product categories.
    GET /api/categories/
    GET /api/categories/{id}/
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only: list and retrieve products. Supports filtering by
    category and a basic text search via query params.
    GET /api/products/
    GET /api/products/?category=1
    GET /api/products/?search=shoe
    GET /api/products/{id}/
    """
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Products.objects.all()
        category_id = self.request.query_params.get('category')
        search = self.request.query_params.get('search')

        if category_id:
            queryset = queryset.filter(category=category_id)
        if search:
            queryset = Products.search(search)
            if category_id:
                queryset = queryset.filter(category=category_id)

        return queryset


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only: an authenticated customer's own orders.
    GET /api/orders/            (only the logged-in user's orders)
    GET /api/orders/{id}/       (404s if it isn't yours)
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user).order_by('-date')

    def get_object(self):
        obj = super().get_object()
        if obj.customer_id != self.request.user.id:
            raise PermissionDenied('You do not have access to this order.')
        return obj

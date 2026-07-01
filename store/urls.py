from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views.home import Index, store
from .views.signup import Signup
from .views.login import Login, logout
from .views.cart import Cart
from .views.checkout import CheckOut
from .views.orders import OrderView
from .views import api

router = DefaultRouter()
router.register(r'products', api.ProductViewSet, basename='api-products')
router.register(r'categories', api.CategoryViewSet, basename='api-categories')
router.register(r'orders', api.OrderViewSet, basename='api-orders')

urlpatterns = [
    path('', Index.as_view(), name='homepage'),
    path('store', store, name='store'),

    path('signup', Signup.as_view(), name='signup'),
    path('login', Login.as_view(), name='login'),
    path('logout', logout, name='logout'),

    path('cart', Cart.as_view(), name='cart'),
    path('orders', OrderView.as_view(), name='orders'),
    path('check-out', CheckOut.as_view(), name='checkout'),

    path('api/', include(router.urls)),
]

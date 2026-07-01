from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View

from store.models.orders import Order
from store.models.products import Products


@method_decorator(login_required, name='dispatch')
class CheckOut(View):

    def get(self, request):
        cart = request.session.get('cart') or {}

        if not cart:
            messages.info(request, 'Your cart is empty.')
            return redirect('cart')

        products = Products.objects.filter(id__in=list(cart.keys()))
        cart_items = []
        grand_total = 0

        for product in products:
            quantity = cart[str(product.id)]
            total = product.price * quantity
            grand_total += total
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': total,
            })

        return render(request, 'checkout.html', {
            'cart_items': cart_items,
            'grand_total': grand_total,
        })

    def post(self, request):
        address = request.POST.get('address', '').strip()
        phone = request.POST.get('phone', '').strip()

        cart = request.session.get('cart')

        if not cart:
            return redirect('cart')

        if not address or not phone:
            messages.error(request, 'Please provide both address and phone number.')
            return redirect('checkout')

        products = Products.objects.filter(id__in=list(cart.keys()))

        for product in products:
            quantity = cart[str(product.id)]

            order = Order(
                product=product,
                customer=request.user,
                quantity=quantity,
                price=product.price,
                address=address,
                phone=phone,
            )
            order.save()

            # Reduce stock, never going below zero.
            if product.stock >= quantity:
                product.stock -= quantity
            else:
                product.stock = 0
            product.save()

        request.session['cart'] = {}
        messages.success(request, 'Your order has been placed successfully!')

        return redirect('orders')

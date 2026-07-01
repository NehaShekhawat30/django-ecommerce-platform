from django.shortcuts import render
from django.views import View
from store.models.products import Products


class Cart(View):

    def get(self, request):

        cart = request.session.get('cart')

        if not cart:
            cart = {}

        ids = list(cart.keys())

        products = Products.objects.filter(id__in=ids)

        
        
        cart_items = []
        grand_total = 0

        for product in products:

            quantity = cart[str(product.id)]

            total = product.price * quantity

            grand_total += total

            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': total
            })

        return render(
            request,
            'cart.html',
        {
            'cart_items': cart_items,
            'grand_total': grand_total
        }
)
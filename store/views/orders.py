from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View

from store.models.orders import Order


@method_decorator(login_required, name='dispatch')
class OrderView(View):

    def get(self, request):
        orders = Order.get_orders_by_customer(request.user)
        grand_total = sum(order.total for order in orders)

        return render(
            request,
            'orders.html',
            {
                'orders': orders,
                'grand_total': grand_total,
            }
        )

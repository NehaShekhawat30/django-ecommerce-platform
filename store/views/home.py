from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View

from store.models.products import Products
from store.models.category import Category

PRODUCTS_PER_PAGE = 12


def _get_filtered_products(request):
    category_id = request.GET.get('category')
    query = request.GET.get('q', '').strip()

    products = Products.objects.all()

    if category_id:
        products = products.filter(category=category_id)

    if query:
        products = Products.search(query)
        if category_id:
            products = products.filter(category=category_id)

    return products


def _paginated_context(request):
    products = _get_filtered_products(request)
    categories = Category.objects.all()

    paginator = Paginator(products, PRODUCTS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return {
        'products': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': request.GET.get('category', ''),
        'query': request.GET.get('q', ''),
        'total_results': paginator.count,
    }


class Index(View):

    def get(self, request):
        return render(request, 'home.html', _paginated_context(request))

    @method_decorator(login_required)
    def post(self, request):
        product_id = request.POST.get('product')
        remove = request.POST.get('remove')

        if not Products.objects.filter(id=product_id).exists():
            messages.error(request, 'That product no longer exists.')
            return redirect('homepage')

        cart = request.session.get('cart')

        if not cart:
            cart = {}

        quantity = cart.get(product_id)

        if quantity:
            if remove:
                if quantity <= 1:
                    cart.pop(product_id)
                else:
                    cart[product_id] = quantity - 1
            else:
                cart[product_id] = quantity + 1
        else:
            cart[product_id] = 1

        request.session['cart'] = cart

        return redirect(request.POST.get('next') or 'homepage')


def store(request):
    return render(request, 'home.html', _paginated_context(request))

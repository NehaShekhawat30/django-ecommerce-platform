from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from store.models.category import Category
from store.models.products import Products
from store.models.orders import Order


def make_image():
    return SimpleUploadedFile(
        'test.gif',
        b'GIF87a\x01\x00\x01\x00\x80\x01\x00\x00\x00\x00ccc,\x00'
        b'\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;',
        content_type='image/gif',
    )


class AuthTests(TestCase):
    def test_signup_creates_user_with_hashed_password(self):
        response = self.client.post(reverse('signup'), {
            'first_name': 'Jane',
            'last_name': 'Doe',
            'email': 'jane@example.com',
            'phone': '9876543210',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
        })
        self.assertEqual(response.status_code, 302)

        user = User.objects.get(username='jane@example.com')
        # Password must never be stored in plain text.
        self.assertNotEqual(user.password, 'StrongPass123')
        self.assertTrue(user.check_password('StrongPass123'))
        self.assertTrue(hasattr(user, 'customer_profile'))

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(reverse('signup'), {
            'first_name': 'Jane',
            'email': 'jane2@example.com',
            'password': 'StrongPass123',
            'confirm_password': 'Different123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='jane2@example.com').exists())

    def test_login_with_correct_credentials(self):
        User.objects.create_user(username='bob@example.com', email='bob@example.com', password='Password123')
        response = self.client.post(reverse('login'), {
            'email': 'bob@example.com',
            'password': 'Password123',
        })
        self.assertEqual(response.status_code, 302)

    def test_login_with_wrong_password_fails(self):
        User.objects.create_user(username='bob2@example.com', email='bob2@example.com', password='Password123')
        response = self.client.post(reverse('login'), {
            'email': 'bob2@example.com',
            'password': 'WrongPassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse('_auth_user_id' in self.client.session)


class OrderIsolationTests(TestCase):
    """
    Regression tests for the original bug where checkout attached every
    order to Customer.objects.first() and the orders page showed every
    order in the database to every visitor.
    """

    def setUp(self):
        self.category = Category.objects.create(name='Electronics')
        self.product = Products.objects.create(
            name='Test Widget',
            price=100,
            category=self.category,
            stock=10,
            image=make_image(),
        )
        self.user_a = User.objects.create_user(username='a@example.com', email='a@example.com', password='Password123')
        self.user_b = User.objects.create_user(username='b@example.com', email='b@example.com', password='Password123')

    def test_checkout_attaches_order_to_logged_in_user(self):
        self.client.login(username='a@example.com', password='Password123')
        session = self.client.session
        session['cart'] = {str(self.product.id): 2}
        session.save()

        response = self.client.post(reverse('checkout'), {
            'address': '123 Test St',
            'phone': '9999999999',
        })
        self.assertEqual(response.status_code, 302)

        order = Order.objects.get(product=self.product)
        self.assertEqual(order.customer, self.user_a)
        self.assertEqual(order.quantity, 2)
        self.assertEqual(order.total, 200)

    def test_checkout_reduces_stock(self):
        self.client.login(username='a@example.com', password='Password123')
        session = self.client.session
        session['cart'] = {str(self.product.id): 3}
        session.save()

        self.client.post(reverse('checkout'), {
            'address': '123 Test St',
            'phone': '9999999999',
        })

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 7)

    def test_user_cannot_see_another_users_orders(self):
        Order.objects.create(
            product=self.product,
            customer=self.user_a,
            quantity=1,
            price=100,
        )

        self.client.login(username='b@example.com', password='Password123')
        response = self.client.get(reverse('orders'))

        self.assertNotContains(response, 'Test Widget')
        self.assertEqual(len(response.context['orders']), 0)

    def test_anonymous_user_redirected_from_checkout(self):
        response = self.client.get(reverse('checkout'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_anonymous_user_redirected_from_orders(self):
        response = self.client.get(reverse('orders'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)


class ProductSearchTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Books')
        Products.objects.create(name='Python Guide', price=500, category=self.category, image=make_image())
        Products.objects.create(name='Cooking Basics', price=300, category=self.category, image=make_image())

    def test_search_filters_by_name(self):
        response = self.client.get(reverse('homepage'), {'q': 'python'})
        self.assertContains(response, 'Python Guide')
        self.assertNotContains(response, 'Cooking Basics')


class ApiTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Electronics')
        self.product = Products.objects.create(
            name='API Widget', price=250, category=self.category, stock=5, image=make_image(),
        )
        self.user = User.objects.create_user(username='api@example.com', email='api@example.com', password='Password123')

    def test_products_list_is_public(self):
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 1)

    def test_orders_endpoint_requires_auth(self):
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, 403)

    def test_orders_endpoint_returns_only_own_orders(self):
        other_user = User.objects.create_user(username='other@example.com', email='other@example.com', password='Password123')
        Order.objects.create(product=self.product, customer=other_user, quantity=1, price=250)

        self.client.login(username='api@example.com', password='Password123')
        response = self.client.get('/api/orders/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 0)


class StorefrontPaginationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Electronics')
        for i in range(25):
            Products.objects.create(
                name=f'Widget {i}', price=100 + i, category=self.category, image=make_image(),
            )

    def test_homepage_paginates_to_twelve_per_page(self):
        response = self.client.get(reverse('homepage'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['products']), 12)
        self.assertEqual(response.context['total_results'], 25)

    def test_homepage_second_page_returns_different_products(self):
        page1 = self.client.get(reverse('homepage'))
        page2 = self.client.get(reverse('homepage'), {'page': 2})

        page1_ids = {p.id for p in page1.context['products']}
        page2_ids = {p.id for p in page2.context['products']}

        self.assertEqual(len(page2.context['products']), 12)
        self.assertEqual(page1_ids.isdisjoint(page2_ids), True)


class SeedCatalogTests(TestCase):
    def test_seed_command_creates_a_large_varied_catalog(self):
        call_command('seed_demo_data', '--skip-images')

        self.assertGreaterEqual(Products.objects.count(), 300)
        self.assertGreaterEqual(Category.objects.count(), 10)

        # Every seeded product should have a real description, not a placeholder.
        blank_descriptions = Products.objects.filter(description='').count()
        self.assertEqual(blank_descriptions, 0)

    def test_seed_command_is_idempotent(self):
        call_command('seed_demo_data', '--skip-images')
        first_count = Products.objects.count()

        call_command('seed_demo_data', '--skip-images')
        second_count = Products.objects.count()

        self.assertEqual(first_count, second_count)

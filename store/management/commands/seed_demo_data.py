import hashlib
import os

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from store.models.category import Category
from store.models.products import Products

from .catalog import CATALOG
from .placeholder_image import generate_placeholder


def _stable_stock(name):
    """Return a deterministic stock count between 5 and 99."""
    digest = hashlib.md5(name.encode()).hexdigest()
    return 5 + (int(digest[:4], 16) % 95)


class Command(BaseCommand):
    help = (
        'Seeds the demo catalog (300+ products across 16 categories) '
        'and optionally creates an admin superuser.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-images',
            action='store_true',
            help='Skip generating placeholder images (faster, useful for CI/tests).',
        )
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete existing products and categories before reseeding.',
        )

    def handle(self, *args, **options):
        skip_images = options['skip_images']

        if options['reset']:
            Products.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write(self.style.WARNING('Cleared existing products and categories.'))

        category_objs = {}
        for cat_data in CATALOG:
            obj, created = Category.objects.get_or_create(name=cat_data['name'])
            category_objs[cat_data['name']] = obj
            if created:
                self.stdout.write(f"Created category: {cat_data['name']}")

        created_count = 0
        skipped_count = 0

        for cat_data in CATALOG:
            category = category_objs[cat_data['name']]
            accent = cat_data['color']

            for product in cat_data['products']:
                variants = product.get('variants')
                variant_list = variants if variants else [None]

                for variant in variant_list:
                    full_name = f"{product['name']} - {variant}" if variant else product['name']

                    if Products.objects.filter(name=full_name).exists():
                        skipped_count += 1
                        continue

                    obj = Products(
                        name=full_name,
                        price=product['price'],
                        category=category,
                        description=product['description'],
                        stock=_stable_stock(full_name),
                    )

                    if not skip_images:
                        image_bytes = generate_placeholder(
                            product_name=product['name'],
                            category_name=cat_data['name'],
                            accent_hex=accent,
                        )
                        filename = f"{full_name.lower().replace(' ', '-').replace('/', '-')}.png"
                        obj.image.save(filename, ContentFile(image_bytes), save=False)

                    obj.save()
                    created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Created {created_count} products ({skipped_count} already existed and were skipped).'
        ))

        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write('Superuser already exists, skipping.')
        else:
            password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
            if password:
                username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
                email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@example.com')
                User.objects.create_superuser(
                    username=username,
                    email=email,
                    password=password,
                )
                self.stdout.write(self.style.SUCCESS(
                    f'Created superuser using username: {username}.'
                ))
            else:
                self.stdout.write(self.style.WARNING(
                    'No superuser created. Set DJANGO_SUPERUSER_PASSWORD or run '
                    'python manage.py createsuperuser.'
                ))

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))

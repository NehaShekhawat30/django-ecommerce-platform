# Store — Full-Stack E-Commerce Platform

A Django e-commerce application with session-based cart, secure authentication,
order management, and a REST API. Built and deployed as a portfolio project.

## Features

- **Product catalog** of 300+ products across 16 categories, with category filtering, keyword search, and pagination
- **Session-based shopping cart** — add, increment, and decrement items without needing an account
- **Secure authentication** — signup and login backed by Django's built-in auth system
- **Checkout & order history** — orders are scoped to the logged-in user; stock is decremented automatically when an order is placed
- **REST API** built with Django REST Framework — public read access to products/categories, authenticated access to a user's own orders
- **Django admin** for managing products, categories, customers, and orders
- **17 automated tests** covering authentication, order isolation between users, stock handling, search, pagination, and the API
- Production-oriented configuration: environment-based settings, WhiteNoise for static files, PostgreSQL support, and a Render blueprint

## Tech Stack

Django 6, Django REST Framework, SQLite (development) / PostgreSQL (production), Bootstrap 5, Pillow, WhiteNoise, Gunicorn, Render.

## Demo Catalog

The seed command populates 16 categories with 300+ hand-written products and descriptions, including realistic size/color variants.

Product images are generated placeholders, keeping the demo storefront visually consistent without relying on stock photography or external image APIs. Replace them through the Django admin when using your own catalog.

## Architecture & Security Notes

- Django's built-in User model handles password hashing, sessions, and authentication.
- Checkout associates each order with the authenticated user.
- The orders page and /api/orders/ endpoint return only the authenticated user's own orders.
- Product stock is tracked and decremented during checkout.
- The demo seed command does not create a superuser with a hard-coded password. Set DJANGO_SUPERUSER_PASSWORD in your environment before seeding if you want it to create one; otherwise run python manage.py createsuperuser.

## Getting Started Locally

    git clone https://github.com/NehaShekhawat30/django-ecommerce-platform.git
    cd django-ecommerce-platform

    python -m venv venv
    source venv/bin/activate      # Windows: venv\Scripts\activate

    pip install -r requirements.txt
    cp .env.example .env          # then edit .env if needed

    python manage.py migrate
    python manage.py seed_demo_data
    python manage.py runserver

Visit http://127.0.0.1:8000.

To create an admin account, run:

    python manage.py createsuperuser

Or set DJANGO_SUPERUSER_PASSWORD (and optionally DJANGO_SUPERUSER_USERNAME and DJANGO_SUPERUSER_EMAIL) before running the seed command. Never commit real credentials or use a shared demo password in a public deployment.

### Running tests

    python manage.py test store

## REST API

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| /api/products/ | GET | Public | List products. Supports ?category=<id> and ?search=<query> |
| /api/products/<id>/ | GET | Public | Product detail |
| /api/categories/ | GET | Public | List categories |
| /api/orders/ | GET | Required | The logged-in user's own orders |
| /api/orders/<id>/ | GET | Required | Order detail, only when it belongs to the authenticated user |

## Deploying to Render

This repository includes a render.yaml blueprint.

1. In Render, create a new Blueprint and connect this repository.
2. Review the services and environment variables defined by the blueprint.
3. Deploy, then seed the catalog from the service shell with python manage.py seed_demo_data.
4. Create an admin account with python manage.py createsuperuser if one is needed.

Before making a deployment public, verify that DEBUG=False, a strong secret key is configured, and no development credentials are in use.

## Project Structure

    django-ecommerce-platform/
    ├── ecommerce/          # project settings, URLs, WSGI
    ├── store/
    │   ├── models/         # Category, Customer, Products, Order
    │   ├── views/          # storefront, authentication, cart, checkout, API
    │   ├── templates/      # Bootstrap-based templates
    │   ├── management/commands/
    │   ├── serializers.py
    │   ├── signals.py
    │   └── tests.py
    ├── requirements.txt
    ├── build.sh
    ├── render.yaml
    └── manage.py

## Future Improvements

- Payment gateway integration (Razorpay/Stripe)
- Product reviews and ratings
- Email confirmation on order placement
- Order-status management beyond the default Django admin

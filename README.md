# Store — Full-Stack E-Commerce Platform

A Django e-commerce application with session-based cart, secure authentication,
order management, and a REST API. Built and deployed as a portfolio project.

**Live demo:** _add your Render URL here after deploying_

## Features

- **Product catalog** of 300+ products across 16 categories, with category filtering, keyword search, and pagination
- **Session-based shopping cart** — add, increment, and decrement items without needing an account
- **Secure authentication** — signup and login backed by Django's `auth` system (passwords are salted and hashed, never stored in plain text)
- **Checkout & order history** — orders are scoped to the logged-in user; stock is decremented automatically when an order is placed
- **REST API** built with Django REST Framework — public read access to products/categories, authenticated access to a user's own orders
- **Django admin** for managing products, categories, customers, and orders
- **17 automated tests** covering authentication, order isolation between users, stock handling, search, pagination, and the API
- Production-ready: environment-based configuration, WhiteNoise for static files, PostgreSQL support, deploys to Render with one `render.yaml` blueprint

## Tech Stack

Django 6, Django REST Framework, SQLite (dev) / PostgreSQL (production), Bootstrap 5, Pillow, WhiteNoise, Gunicorn, Render.

## Demo Catalog

`seed_demo_data` populates 16 categories (Electronics, Clothing, Footwear,
Home & Kitchen, Books, Sports & Outdoors, Beauty, Toys, Office, Pet Supplies,
Garden, Automotive, Musical Instruments, Groceries, Baby & Kids, and Watches &
Accessories) with 300+ hand-written products and descriptions, including
realistic size/color variants for many items (e.g. a t-shirt seeded across
four sizes).

Since sourcing 300+ unique real product photos isn't practical for a demo
catalog, each product gets a clean, generated placeholder image — a flat
color tile per category with the product name on it (see
`store/management/commands/placeholder_image.py`). This keeps the storefront
visually consistent without relying on stock photography or external image
APIs. Swap in real photos by re-uploading images through the Django admin.

## Architecture Notes

This project originally used a custom `Customer` model with a plaintext
`password` field and no real session authentication. It was rebuilt so that:

- `Customer` is now a one-to-one **profile** model linked to Django's built-in
  `User`, so authentication (hashing, sessions, login/logout) is handled by
  Django itself instead of hand-rolled code.
- Checkout attaches each order to `request.user` rather than an arbitrary
  "first customer in the database."
- The orders page and `/api/orders/` endpoint only ever return the
  authenticated user's own orders.
- Product `stock` is tracked and decremented on checkout.

## Getting Started Locally

```bash
git clone <your-repo-url>
cd ecommerce
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env          # then edit .env if needed

python manage.py migrate
python manage.py seed_demo_data   # creates 300+ products across 16 categories + admin login
python manage.py runserver
```

Visit `http://127.0.0.1:8000`. The seed command creates an admin login at
`/admin` — username `admin`, password `AdminPass123!` (change this before
deploying anywhere public). Seeding takes roughly 10-15 seconds since it
generates a placeholder image per product; use `--skip-images` to seed
products without images (useful for quick testing), or `--reset` to wipe and
reseed from scratch.

### Running tests

```bash
python manage.py test store
```

## REST API

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/api/products/` | GET | Public | List products. Supports `?category=<id>` and `?search=<query>` |
| `/api/products/<id>/` | GET | Public | Product detail |
| `/api/categories/` | GET | Public | List categories |
| `/api/orders/` | GET | Required | The logged-in user's own orders |
| `/api/orders/<id>/` | GET | Required | Order detail (only if it belongs to you) |

Browsable API available at `/api/products/` in a browser when logged in via
the Django session.

## Deploying to Render

This repo includes a `render.yaml` blueprint.

1. Push this project to a GitHub repository.
2. In Render, choose **New > Blueprint** and point it at your repo.
3. Render reads `render.yaml`, provisions a free PostgreSQL database, and
   builds the web service automatically (`build.sh` installs dependencies,
   collects static files, and runs migrations; `SECRET_KEY` is generated for
   you).
4. After the first deploy, open the **Shell** tab for the service and run:
   ```bash
   python manage.py seed_demo_data
   ```
   to populate the 300+ product catalog and an admin login.
5. Visit the URL Render gives you.

### Manual setup (without the blueprint)

If you'd rather configure things by hand: create a Web Service pointing at
this repo with build command `./build.sh` and start command
`gunicorn ecommerce.wsgi:application`, then add a PostgreSQL instance and set
these environment variables on the web service: `SECRET_KEY`, `DEBUG=False`,
`DATABASE_URL` (from the Postgres instance's connection string).

## Project Structure

```
ecommerce/
├── ecommerce/          # project settings, urls, wsgi
├── store/
│   ├── models/          # Category, Customer, Products, Order
│   ├── views/            # home, signup, login, cart, checkout, orders, api
│   ├── templates/        # Bootstrap-based HTML templates
│   ├── management/commands/
│   │   ├── seed_demo_data.py
│   │   ├── catalog.py          # 300+ product catalog data
│   │   └── placeholder_image.py # generates category-colored placeholder images
│   ├── serializers.py    # DRF serializers
│   ├── signals.py        # auto-creates a Customer profile on signup
│   └── tests.py
├── requirements.txt
├── build.sh             # Render build script
├── render.yaml          # Render blueprint
└── manage.py
```

## What I'd Add Next

- Payment gateway integration (Razorpay/Stripe)
- Product reviews and ratings
- Email confirmation on order placement
- Admin dashboard for order status updates beyond the default Django admin

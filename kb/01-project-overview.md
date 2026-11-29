# 01 — Project Overview

## What this is

A **Django e-commerce + admin platform** for a multi-tier grocery supply chain.
Brand: **"Shop"**; codebase: `lakrish_mart`. Working folder: `Cart`.

Not a single open marketplace — a network of independent shop storefronts. A
shopper only sees products inside one shop's context (after login or invite link).
No products on the public home page.

## Tech stack

- Python 3.11, Django 4.2, SQLite (local) / PostgreSQL (production)
- Django REST Framework for the API layer
- `django-axes` for login rate-limiting
- `whitenoise` for static files in production
- `gunicorn` as the WSGI server
- Bootstrap 5 + Bootstrap Icons for the UI

## How to run (Linux)

```bash
source venv/bin/activate
python3 manage.py migrate
DEBUG=True python3 manage.py runserver 127.0.0.1:8888
```

Copy `.env.example` → `.env` and fill `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`.

Dev admin login: `9000000005` / `admin123`.

## Key root files

| File | Purpose |
|------|---------|
| `manage.py` | Django entry point |
| `backup.py` | One-command full-project backup (DB + media + .env) |
| `scripts/seed_products.py`, `scripts/seed_distributors.py`, `scripts/setup_data.py` | Seed data |
| `scripts/` | Seeding + smoke-audit + reporting helpers |
| `lakrish_mart/ui_config.py` | `DEFAULT_BRAND_NAME`, `THEME_PRESET_COLORS`, sidebar item config |
| `lakrish_mart/codegen.py` | `unique_code()`, `initials_code()`, `alnum()` for SKU/code generation |
| `lakrish_mart/activity_logger.py` | `act` singleton — central business event logger |

## Indian number formatting

All rupee amounts and quantities use Indian digit grouping (lakh/crore), not
Western thousands.

- **Never use** `humanize.intcomma` — it gives `762,336` instead of `7,62,336`.
- **Use `|inr`** from `products/templatetags/qty_tags.py` for all money.
- Use `|human_qty` / `|exact_qty` for stock quantities.
- Load with `{% load qty_tags %}` in every template that shows money or stock.

## GitHub

- Repository: https://github.com/vishnuubuntuos/cart
- Branch: `main`

See `kb/15-git-and-linux-workflow.md` for the full push workflow.

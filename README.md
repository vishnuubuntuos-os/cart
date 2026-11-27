# Lakrish Mart

Django e-commerce and admin platform for a multi-tier grocery supply chain.

## GitHub Publishing Notes

- Do not commit secrets: `.env` is ignored by `.gitignore`.
- Local artifacts such as `venv/`, `.venv/`, `db.sqlite3`, generated media, and
  the `_backup/` folder are all gitignored.
- Use `.env.example` as the template for environment variables.

## Local Run (Linux)

```bash
# Create virtual environment (one-time)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create database
python3 manage.py migrate

# Run server
DEBUG=True python3 manage.py runserver 127.0.0.1:8888
```

Open: http://127.0.0.1:8888/

## Environment Variables

Copy `.env.example` to `.env` and fill values:

- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `DATABASE_URL` (optional, for PostgreSQL in production)

## Dev credentials (local DB only — never use in production)

- Admin: `9000000005` / `admin123`
- Supplier: `9100000010` (Green Farms Organics)
- Stockist: `9000000004`
- Distributor (wholesale): `9710000004` (Coimbatore Wholesale)
- Marketplace (shop): `9100000020` (Anna Nagar Organics)
- Customer: `9100000033`

## Key commands

```bash
python3 manage.py check                   # Django system health check
python3 manage.py makemigrations --check  # Check for missing migrations
python3 manage.py test                    # Run full test suite
python3 manage.py auto_restock            # Trigger auto-restock (add to cron)
python3 backup.py                         # Create a full project backup zip
```

## Project knowledge base

The `kb/` folder has detailed articles on every part of the system.
Start with `kb/README.md`.

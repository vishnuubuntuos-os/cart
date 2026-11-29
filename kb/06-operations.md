# 06 — Operations

## Backups

```bash
python3 backup.py          # zips DB + media + .env to ../Cart-backups/Cart_<timestamp>.zip
python3 backup.py --list   # list existing backups
```

Always back up before a migration or destructive change.
Name convention for manual DB snapshots: `db.sqlite3.bak-before-{label}-{timestamp}`.

## Seed scripts (run order for a fresh DB)

```bash
python3 scripts/setup_data.py        # 1. Admin user + SiteSettings
python3 scripts/seed_products.py     # 2. Categories, suppliers, products, variants
python3 scripts/seed_distributors.py # 3. Stockist, wholesaler, shops, customers
```

Destructive demo-only seeds (`scripts/minimal_seed.py`, `scripts/mass_seed_scale.py`)
require `LAKRISH_DB_MODE=demo` AND `LAKRISH_ALLOW_DESTRUCTIVE_SEED=YES` — never run on `db.sqlite3`.

## Demo data for bundle testing

```bash
python3 scripts/bundle_demo_setup.py    # safe to re-run; resets demo stock/rules
python3 scripts/bulk_singles_sim.py     # runs real customer checkouts, checks stock
python3 scripts/bulk_test_orders.py     # creates test orders
```

## Dev credentials (local DB only)

| Role | Username | What |
|---|---|---|
| Admin | `9000000005` | Full admin |
| Supplier | `9100000010` | Green Farms Organics |
| Stockist | `9000000004` | Stockist |
| Wholesaler (UI: Distributor) | `9710000004` | Coimbatore Wholesale |
| Distributor (UI: Marketplace) | `9100000020` | Anna Nagar Organics |
| Customer | `9100000033` | Customer under Anna Nagar |

## Log files (`logs/` — gitignored)

| File | Content |
|---|---|
| `requests_{timestamp}.log` | One line per request (fresh file each server start, keeps 7 most recent) |
| `activity.log` | Business events — rotating, max 10 MB, 5 backups |
| `security.log` | Auth/permission warnings |
| `_non_server.log` | Management command runs (reused, never accumulates) |

## SiteSettings fields (`admin_panel/models.py`)

| Field | Default | Purpose |
|---|---|---|
| `rentals_enabled` | `False` | Master switch for all rentals |
| `account_hard_delete_after_days` | `2` | Grace period before purge |
| `demo_mode_enabled` | `False` | Enables walkthrough mode |
| `demo_allow_quick_login` | `True` | One-click login links |
| `demo_block_transactions` | `True` | Blocks order/payment POSTs in demo |

## Production deploy (Render)

`render.yaml` configures the Render deployment. Build command runs `migrate`
automatically. Back up the Render database before deploying if it has live data.

# 06b — Operations

## Health checks (run before every push)

```bash
python3 manage.py check
python3 manage.py makemigrations --check
```

## Backups

`python3 backup.py` creates a timestamped zip of `db.sqlite3`, `media/`, and `.env`.
Output: `../Cart-backups/Cart_<timestamp>.zip`. Never prunes old backups.

**Always back up before a migration or destructive action.**

## Seeding

| Script | Purpose |
|--------|---------|
| `setup_data.py` | Minimal bootstrap (admin user + site settings) |
| `seed_products.py` | Categories, suppliers, products, variants |
| `seed_distributors.py` | Stockist, wholesaler, distributor/shop, customers |
| `scripts/full_test_seed.py` | Full realistic dataset for manual testing |
| `scripts/bundle_demo_setup.py` | Demo products for bundle chain testing (safe to re-run) |

Fresh DB order: `setup_data.py` → `seed_products.py` → `seed_distributors.py`.

## Management commands

| Command | Purpose |
|---------|---------|
| `python3 manage.py auto_restock` | Triggers auto-restock for all tiers (cron: `0 6 * * *`) |
| `python3 manage.py reissue_skus` | Fixes SKUs from old format (`--dry-run` to preview) |
| `python3 manage.py purge_deleted_accounts` | Archives soft-deleted accounts past grace period |
| `python3 manage.py audit_integrity` | Data integrity checks |
| `python3 manage.py export_project_runbook` | Exports the interactive runbook |
| `python3 manage.py reconcile_stale_prices` | Bulk-processes stale distributor prices |
| `python3 manage.py settle_rentals` | Processes outstanding rental settlements |
| `python3 manage.py seed_templates` | Seeds product templates |
| `python3 manage.py seed_variant_demo` | Seeds demo variants |

See `kb/20-management-commands.md` for the full reference.

## Logs

| File | Content |
|------|---------|
| `logs/requests_<timestamp>.log` | One line per HTTP request; fresh file per server start |
| `logs/activity.log` | Business events (rotating, max 10 MB, 5 backups) |
| `logs/security.log` | Auth/permission warnings |
| `logs/_non_server.log` | Management command runs |

Logger names: `activity`, `security`, `requests`, `django`, `django.request`.

POST lines log field names and safe values. Passwords and tokens show as `***`.
Free text shows a count only.

## Common mistakes

- Using `Product.objects` where `Product.all_objects` is needed (or vice versa).
- Calling `get_stockist_price` for an own-product.
- Direct `order.status = ...` assignment — use `order.transition_status()`.
- `humanize.intcomma` for Indian amounts — use `|inr`.
- Forgetting `select_for_update()` on loose stock deductions.
- Hardcoding URLs — always use `reverse()` / `{% url %}`.
- Forgetting `{% csrf_token %}` in a POST form.

# 20 — Management Commands

## Regular use

```bash
python3 manage.py migrate                   # apply migrations
python3 manage.py makemigrations            # create migration after model change
python3 manage.py makemigrations --check    # verify no model change is unmigrated
python3 manage.py check                     # Django system health check
python3 manage.py collectstatic             # copy static files to staticfiles/
```

## Project-specific commands

| Command | App | Purpose |
|---|---|---|
| `auto_restock` | `stockist` | Triggers auto-restock for all tiers (stockist, wholesaler, marketplace). Add to cron: `0 6 * * *` |
| `reissue_skus` | `products` | Fixes old-format SKUs. Use `--dry-run` first to preview. Safe to re-run. |
| `purge_deleted_accounts` | `admin_panel` | Archives soft-deleted accounts past grace period. Also runs lazily when admin opens Deleted list. |
| `audit_integrity` | `admin_panel` | Checks DB integrity (orphaned records, inconsistent states). |
| `export_project_runbook` | `admin_panel` | Regenerates `project_runbook.html` from code. |
| `reconcile_stale_prices` | `distributors` | Bulk-resolves stale `DistributorVariantPrice` rows after supplier price changes. |
| `seed_templates` | `products` | Seeds product templates. |
| `seed_variant_demo` | `products` | Seeds demo variant data. |
| `settle_rentals` | `rentals` | Processes rental settlements. |

## Purge logic (`admin_panel/purge.py`)

```python
from admin_panel.purge import purge_due_accounts
count = purge_due_accounts()
# Sets is_purged=True for every soft-deleted user past the grace period.
# Logs each purge to activity.log. Idempotent — safe to call repeatedly.
```

Grace period: `SiteSettings.account_hard_delete_after_days` (default 2).

## Cron setup (Linux)

```bash
crontab -e
# Add:
0 6 * * * cd /home/vishnu/Documents/Projects/Cart && source venv/bin/activate && python3 manage.py auto_restock
0 3 * * * cd /home/vishnu/Documents/Projects/Cart && source venv/bin/activate && python3 manage.py purge_deleted_accounts
```

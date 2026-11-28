# 20 — Management Commands

All management commands in the project.

## Running

```bash
python3 manage.py <command> [options]
```

## Commands

| Command | App | Purpose |
|---------|-----|---------|
| `auto_restock` | `stockist` | Triggers auto-restock for all tiers. Add to cron: `0 6 * * *`. |
| `reissue_skus` | `products` | Fixes SKUs from old format. Use `--dry-run` to preview. Never changes SKUs that already match the new format. |
| `purge_deleted_accounts` | `admin_panel` | Archives soft-deleted accounts whose grace period has elapsed. Safe to run repeatedly. |
| `audit_integrity` | `admin_panel` | Data integrity checks (FK orphans, duplicate accounts, etc.). |
| `export_project_runbook` | `admin_panel` | Exports the interactive project runbook to a static file. |
| `reconcile_stale_prices` | `distributors` | Bulk-processes stale `DistributorVariantPrice` rows after a supplier price change. |
| `settle_rentals` | `rentals` | Processes outstanding rental settlements. |
| `seed_templates` | `products` | Seeds product templates for the template picker. |
| `seed_variant_demo` | `products` | Seeds demo product variants (for testing). |
| `compile_messages` | `admin_panel` | Compiles i18n translation catalogs (wrapper around `compilemessages`). |

## Notes

- `purge_deleted_accounts` is also called lazily when an admin opens a Deleted
  list page, so it works even without a cron job.
- `reissue_skus` is a one-time repair tool. Running it again after a clean run
  changes nothing.
- `reconcile_stale_prices` processes prices where `DistributorVariantPrice.price_stale=True`.
  Logic lives in `distributors/services.py`.

## Health checks (not management commands, but run before pushing)

```bash
python3 manage.py check
python3 manage.py makemigrations --check
python3 manage.py showmigrations | grep '\[ \]'   # check for unapplied migrations
```

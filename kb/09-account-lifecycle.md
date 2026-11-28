# 09 — Account Lifecycle

**Source of truth for account lifecycle.** Suspension login/visibility rules: `08-supplier-suspension.md`.

## Stages

```
Active ──suspend──▶ Suspended ──delete──▶ Deleted ──(grace or manual)──▶ Purged
  ▲                    │                     │
  └── activate ◀───────┘      restore ◀──────┘
```

| Stage | Log in? | Catalogue? | Restorable? | Actions |
|-------|---------|-----------|------------|---------|
| Active | Yes | Yes | — | Suspend |
| Suspended | No | Buffer drain (KB 08) | — | Activate, Delete |
| Deleted (soft) | No | No | **Yes** | Restore, Delete permanently |
| Purged (hard) | No | No | No | None |

## Soft-delete fields (on `accounts.User`)

| Field | Meaning |
|-------|---------|
| `is_deleted` | Soft-deleted. `User.objects` hides; `User.all_objects` sees. |
| `deleted_at` | When soft-deleted. Start of grace clock. |
| `deleted_by` | Who deleted it. |
| `is_purged` | Permanently archived. Never restorable. |
| `purged_at` | When purged. |

Methods: `User.soft_delete()`, `User.restore()`, `User.purge()`.

## Why hard delete is an archive flag

A partner with past orders and payments cannot be physically deleted without
corrupting order history. "Hard delete" = `is_purged=True`; the row stays, but
the account is gone for every practical purpose.

## Grace period + purge job

- Setting: `SiteSettings.account_hard_delete_after_days` (default **2**).
- Purge runs two ways (both are safe and idempotent):
  1. `python3 manage.py purge_deleted_accounts` — scheduled job.
  2. Lazy — runs when admin opens a Deleted list page.
- Purge logic: `admin_panel/purge.py::purge_due_accounts()`.
- Logs via `act.user('hard_deleted', ...)`.

## Customers

Managed by their Marketplace (shop), not admin. Same grace-period auto-purge
applies. The purge job also covers customer accounts.

## Status values per model

| UI label | Code model | Status values |
|---------|-----------|--------------|
| Supplier | `suppliers.Supplier` | `approved` / `suspended` |
| Stockist | `stockist.Stockist` | `active` / `suspended` |
| Distributor | `distributors.Wholesaler` | `active` / `suspended` |
| Marketplace / Shop | `distributors.Distributor` | `active` / `suspended` |

## Where implemented

| Concern | Location |
|---------|---------|
| Grace-period setting | `admin_panel/models.py::SiteSettings` |
| Soft-delete / restore / purge | `accounts/models.py::User` |
| Deleted tab + actions | `admin_panel/partner_list_base.html` + `*_list` views |
| Purge command | `admin_panel/management/commands/purge_deleted_accounts.py` |
| Purge logic | `admin_panel/purge.py::purge_due_accounts()` |

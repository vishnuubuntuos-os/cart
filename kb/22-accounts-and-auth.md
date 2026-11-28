# 22 — Accounts & Auth

## Login identifiers

Accepts any of: 10-digit phone, `91`+10-digit, `+91`+10-digit, or email address.
Backend: `accounts.backends.CaseInsensitiveBackend` — tries username, then email,
then phone. Case-insensitive on all three.

Validation helpers (`accounts/utils.py`):
- `is_valid_phone(value)`, `is_valid_email(value)`, `is_valid_username(value)`
- `normalize_phone(value)` — strips `+91`/`91` prefix
- `parse_decimal(raw)`, `parse_int(raw)`, `parse_day(raw)` — shared form parsers

## Role decorators (`accounts/decorators.py`)

```python
@role_required('admin')               # admin only
@role_required('supplier')            # supplier only
@role_required('distributor')         # Marketplace/shop only
@role_required('wholesaler')          # Distributor (wholesale) only
@role_required('stockist')            # Stockist only
@role_required('customer')            # Customer only
@role_required('admin', allow_superuser=True)   # admin or Django superuser
```

`ensure_user_role(request, required_roles, ...)` — the underlying function,
usable inside a view without wrapping.

## Password reset flow

Admin can reset any user. A shop can reset passwords for its own customers only.
`PasswordResetRequest` model: `token` (unique, auto-generated), `expires_at`,
`requested_ip`, `status` (`pending`/`resolved`).

## `active_role` context processor

Injects into every template:
- `active_role` — from session, falls back to `user.primary_role()`
- `user_roles` — list (always one item, single-role policy)
- `has_multiple_roles` — always `False`
- `dark_mode` — from `User.dark_mode`
- `pending_resets` — always `0`

## `CustomerAddress` model

Fields: `label` (Home/Work/Other), `name`, `phone`, `door_number`,
`street_details`, `locality`, `post_office`, `taluk`, `city`, `district`,
`state`, `pincode`, `google_map_link`, `is_default`.

`save()` clears `is_default` on all other addresses when one is set default.

## User soft-delete lifecycle

```python
user.soft_delete(deleted_by='')   # is_deleted=True, is_active=False
user.restore()                    # reverses — blocked if is_purged=True
user.purge()                      # permanent archive — is_purged=True, never restorable
```

`User.objects` = active only. `User.all_objects` = everything including deleted/purged.

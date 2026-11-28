# 23 — Known Structure Notes

Things to be aware of when working in specific areas. Not bugs — just patterns
that accumulated during fast development that need careful handling.

## `transactions` app overlaps with `admin_panel`

`transactions/views.py` has `suspend_user`, `activate_user`, `delete_user`.
`admin_panel/views.py` also manages users (suspend, activate, delete, restore, purge).

**Rule:** New user lifecycle features go in `admin_panel/views.py`. The `transactions`
app exists for the **audit trail models** (`ProductTransaction`, `RoleTransaction`,
`OrderTransaction`, `VariantTransaction`). Its views are legacy — don't add new
user-management views there.

## `products/` has three stock-related files

| File | Purpose |
|---|---|
| `stock_display.py` | Product-list annotations for the stock/products display table |
| `stock_filter.py` | Filter group logic — which filter group a product belongs to (grams vs kg) |
| `stock_base_totals.py` | Downstream totals in base units (grams maths for the supplier page) |

Old names `stock_unit.py` and `stock_units.py` still exist as compatibility shims —
they just re-export from the renamed files. Use the new names in any new code.

## `distributors/` holds two tiers

`distributors/models.py` = shop tier (`Distributor`, `DistributorStock`, etc.)
`distributors/wholesaler_models.py` = wholesale tier (`Wholesaler`, `WholesalerStock`, etc.)

The app name `distributors` matches neither UI label. This is intentional legacy.
Never rename without updating all 45 migrations and every FK reference.

## Large views files

Three files are over 2,000 lines. This is a growth scar, not a bug.

| File | Lines | Contains |
|---|---|---|
| `admin_panel/views.py` | ~3,260 | 60+ views — suppliers, products, orders, users, wholesalers, reports |
| `suppliers/views.py` | ~2,810 | Products, stock, orders, procurement, bulk upload |
| `distributors/views.py` | ~2,120 | Pricing, catalogue, orders, customers, rewards, delivery zones |

**When working in these:** use `Ctrl+F` / grep to find the function. Split a section
into its own file only when you are actively rewriting that section — don't split
proactively as it risks import errors.

## `payments/models.py` still has `PaymentLedgerEntry` and `FinancialAuditLog`

Both have live rows and are actively used. `PaymentLedgerEntry` is queried in
`admin_panel/views.py`. `FinancialAuditLog` is written in `delivery/views.py`.
Neither is dead — leave them in place.

The `Commission` model (old, superseded by `CommissionRule`) was removed in Nov 2026
along with its migration (`payments/0008_remove_commission_model.py`).

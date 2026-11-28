# 08 — Supplier Suspension

**Source of truth for supplier-suspension behaviour.**

## Core principle

Suspension never deletes or overwrites data. It is a computed rule layered on
existing status/stock fields. Reactivating a supplier instantly restores normal
behaviour.

When a supplier is suspended:
1. No tier may order fresh stock from that supplier. `ProductVariant.stock` is
   treated as zero/unavailable.
2. Existing buffer stock held by downstream tiers continues to sell and flow
   **downward** until it drains to zero.
3. A product hides per level as that level's reachable stock hits zero.
4. The supplier cannot log in.

## Rule 1 — Login block

Applies to every partner tier (supplier, stockist, wholesaler, distributor).

Helper: `suppliers/suspension.py::is_user_suspended_partner(user)` — true when
any partner profile is `status='suspended'`.

- Normal login: `accounts/backends.py::CaseInsensitiveBackend` rejects suspended partners.
- Dev utilities (`quick_test_login`, `demo_login`): same check before `login()`.
- Quick Test Login page excludes suspended partners from its user list.
- Message: *"This account is suspended. Contact the admin."*

## Rule 2 — Cannot suspend while an order is in progress

Before suspending, the system checks for in-progress `SupplierShipment` rows:

```python
SupplierShipment.objects.filter(supplier=supplier)
    .exclude(status__in=['received', 'unavailable', 'cancelled'])
```

Blocking statuses: `awaiting`, `delayed`, `confirmed` (Ready), `dispatched`.

In a bulk action, unblocked suppliers are suspended; blocked ones are reported
and skipped.

## Rule 3 — Buffer-stock-aware visibility

For shop `D` (wholesaler `W`, stockist `S`), available stock for a suspended
supplier's product:

```
available(P, D) = DistributorStock(D) + WholesalerStock(W) + StockistInventory(S)
```

`ProductVariant.stock` excluded while suspended.

| Tier | Visible while |
|------|--------------|
| Customer storefront | `available(P, D) > 0` or pending order exists |
| Shop catalogue | stockist + wholesaler (+ shop) stock > 0 |
| Wholesaler catalogue | stockist (+ wholesaler) stock > 0 |
| Stockist catalogue | stockist stock > 0 |

Each product is judged independently.

## Reactivation

Setting supplier back to `approved` removes the suspension gate immediately.
No data migration or stock repair needed.

## Where implemented

| Concern | Location |
|---------|---------|
| Is-suspended check + reachable-stock aggregate | `suppliers/suspension.py` |
| Login block (normal + dev utilities) | `accounts/backends.py`, `accounts/views.py` |
| Suspend guard (single + bulk) | `admin_panel/views.py` |
| Catalogue gating (storefront, cart, shop, stockist) | `products/views.py`, `cart/views.py`, `distributors/views.py`, `stockist/views.py` |
| Downstream stock visibility | `products/stock_display.py::attach_downstream_stock` |

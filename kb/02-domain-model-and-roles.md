# 02 — Domain Model & Roles

> Core rule: **every storefront belongs to a shop.** Products only appear inside
> a shop's context — after login or via invite link. No products on a public page.

## Supply chain

```
Supplier → Stockist → Wholesaler (UI: Distributor) → Distributor (UI: Marketplace/Shop) → Customer
```

One Wholesaler → many Distributors. Shops are isolated — separate customers,
stock, prices. No interconnection between shops under the same Wholesaler.

## The naming map (most important thing in this codebase)

| `User.role` | Model | URL prefix | UI label |
|---|---|---|---|
| `distributor` | `Distributor` | `/distributor/` | **Marketplace** (a shop) |
| `wholesaler` | `Wholesaler` | `/wholesale/` | **Distributor** (wholesale parent) |
| `supplier` | `Supplier` | `/supplier/` | Supplier |
| `stockist` | `Stockist` | `/stockist/` | Stockist |
| `admin` | — | `/admin-panel/` | Admin |
| `customer` | — | — | Customer |

When someone says **"Distributor"** they mean `Wholesaler` (code). When they
say **"Marketplace"** or **"shop"** they mean `Distributor` (code).

## Roles & joining rules

- Customer self-registers. All other roles are granted by admin only.
- **One account = one role.** `has_multiple_roles()` always `False`.
  `User.set_roles([role])` keeps only the first entry.
- Admin is not a customer — no cart, orders, addresses, or rewards.

## Login

- Auth backend: `accounts.backends.CaseInsensitiveBackend`
- Accepts username, email, or phone (10-digit, 91+10, +91+10)
- Suspended partners cannot log in — checked in backend + dev utilities
- `django-axes`: 5 failed attempts → 15-minute lockout

## `build_world()` test factory (from `accounts/factories.py`)

```python
world = build_world()
# world.admin, world.stockist, world.stockist_user
# world.wholesaler, world.wholesaler_user
# world.supplier, world.supplier_user
# world.shop_a, world.shop_a_user   (Distributor = "Marketplace")
# world.shop_b, world.shop_b_user
# world.customer_a (under shop_a), world.customer_b (under shop_b)
# world.shared_product, world.shared_variant
login_as(client, world.admin)
```

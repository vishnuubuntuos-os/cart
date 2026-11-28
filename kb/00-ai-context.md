# 00 — AI Context (Read First in Any Tool)

> **This file is for AI assistants** (Kiro, Claude Code, Cursor, Copilot, etc.).
> Read this before touching any code in this project.
> Human-readable documentation starts at `01-project-overview.md`.

---

## What this project is

A **Django e-commerce + admin platform** for a multi-tier grocery supply chain.
App name: **Lakrish Mart** (`lakrish_mart` settings module). Working folder: `Cart`.
Not a single open marketplace — a network of independent shop storefronts.
A shopper only sees products inside one shop's context (after login or invite link).
Products are **never** shown without a shop context.

**Stack:** Python 3.11, Django 4.2, SQLite (local) / PostgreSQL (production),
Django REST Framework, django-axes, Bootstrap 5, Bootstrap Icons, whitenoise, gunicorn.

**Run locally (Linux):**
```bash
source venv/bin/activate
DEBUG=True python3 manage.py runserver 127.0.0.1:8888
```

**GitHub:** https://github.com/vishnuubuntuos-os/cart — branch `main`.

---

## THE MOST IMPORTANT THING — The naming map

Code identifiers were **never changed** when roles were renamed. Reading code
without knowing this will cause bugs.

| Code `User.role` | Model class | URL prefix | What users see |
|---|---|---|---|
| `distributor` | `Distributor` | `/distributor/` | **Marketplace** (a shop) |
| `wholesaler` | `Wholesaler` | `/wholesale/` | **Distributor** (wholesale parent) |
| `supplier` | `Supplier` | `/supplier/` | Supplier |
| `stockist` | `Stockist` | `/stockist/` | Stockist |
| `admin` | — | `/admin-panel/` | Admin |
| `customer` | — | — | Customer |

When someone says **"Distributor"** they mean the wholesale tier (code: `wholesaler`).
When someone says **"Marketplace"** or **"shop"** they mean the shop tier (code: `distributor`).

---

## Supply chain

```
Supplier → Stockist → Wholesaler (UI: Distributor) → Distributor (UI: Marketplace/Shop) → Customer
```

One Wholesaler → many Distributors (shops). Shops are isolated from each other.

---

## Django apps

| App | Responsibility |
|---|---|
| `accounts` | Custom `User`, roles, soft-delete, addresses |
| `suppliers` | Supplier dashboard, products, stock |
| `products` | `Product`/`ProductVariant`, categories, storefront |
| `cart` | Session + DB cart |
| `orders` | Checkout, order lifecycle |
| `payments` | Payments Center, settlements |
| `admin_panel` | Custom admin sidebar, `SiteSettings`, demo guards |
| `delivery` | Delivery views + DRF API |
| `distributors` | Both shop tier (`Distributor`) and wholesale tier (`Wholesaler`) |
| `stockist` | Stockist inventory, charges, pricing resolver |
| `support` | Support/ops |
| `transactions` | Transaction records, role management |
| `rentals` | Rental equipment, Wallet (real money — not reward points) |

---

## Core rules — never break these

### 1. No hard delete
Every delete sets `is_deleted=True`. Records are admin-restorable. Default
managers hide deleted rows. Never call `.delete()` on a model row in production code.

### 2. One account = one role
`has_multiple_roles()` always returns `False`. `User.set_roles([role])` keeps only
the first entry. Never try to assign two roles to one account.

### 3. Stock only increases through delivery
Manual stock edits may only **reduce**. Stock increases only when a restock
request or order is marked delivered. Exceptions: suppliers set their own stock
freely; a shop's own-product stock has a free "Set" control.

### 4. Shop isolation
- `Product.objects` (default manager) = shared catalogue only. Never returns shop-private products.
- `Product.all_objects` = everything. Use only inside the owning shop's views.
- `ProductVariant.objects.shared()` must be used by all upstream surfaces.

### 5. Indian number formatting
Use `|inr` for money, `|human_qty`/`|exact_qty` for stock quantities.
Load from `products/templatetags/qty_tags.py`. **Never** use `humanize.intcomma`
(it gives Western grouping — wrong for Indian rupees).

### 6. No products on the public home page
Without a shop context there are no products to show. The public home page
shows Login and Sign up only.

---

## Price pipeline

```
Supplier price
  + Stockist charges   (priority: product > supplier > global)
  + Distributor margin (per-weight ₹/kg or per-quantity ₹/unit)
  = Marketplace true cost (the floor — customer price never goes below this)
  + Marketplace margin
  = Customer price (clamped: min(sell, MRP), then max(sell, floor))
```

Resolver: `stockist.models.get_stockist_price(product, variant, stockist, enterprise)`.
Never call this for shop own-products (they have no supply chain).

---

## Coding conventions

- **Function-based views only.** No class-based views.
- **Role decorators** in `accounts/decorators.py`: `@admin_required`,
  `@supplier_required`, `@stockist_required`, `@distributor_required`, `@wholesaler_required`.
- **Always `get_object_or_404`** for user-visible lookups. Never bare `.get()`.
- **Decimal money fields:** `max_digits=10, decimal_places=2`. Use `_round_rupee()` for totals.
- **State machines:** use `order.transition_status(new_status)`. Never assign `order.status` directly.
- **No bare `except:`.** Always catch a specific exception class.
- **No `print()` in production code.** Use `logging.getLogger('activity')`.
- **After any model change:** run `python3 manage.py makemigrations` and commit
  the migration file with the model change — never separately.
- **Max line length:** 120 characters.

---

## Testing

```bash
python3 manage.py test              # full suite
python3 manage.py test stockist     # one app
python3 manage.py test --keepdb     # faster (reuses test DB)
```

Always use `accounts.factories.build_world()` to get test objects — never
create users, suppliers, stockists manually in tests.

**Before pushing — health check:**
```bash
python3 manage.py check
python3 manage.py makemigrations --check
```

---

## Removed features — never reintroduce

- Supplier Earnings page (merged into Payments Center)
- Standalone Settlement History page (merged into Payments Center)
- Telegram bot feature
- Multi-role accounts

---

## Where to read more

| Topic | File |
|---|---|
| Full project overview | `kb/01-project-overview.md` |
| Supply chain & roles (detailed) | `kb/02-domain-model-and-roles.md` |
| Apps & architecture | `kb/03-apps-and-architecture.md` |
| Pricing & stock flow | `kb/04-pricing-and-stock-flow.md` |
| Features catalogue | `kb/05-features.md` |
| Testing & ops | `kb/06-testing-and-ops.md` |
| Supplier shipment routing | `kb/07-supplier-shipment-routing.md` |
| Supplier suspension | `kb/08-supplier-suspension.md` |
| Account lifecycle | `kb/09-account-lifecycle.md` |
| Bundle supply chain | `kb/10-bundle-supply-chain.md` |
| Stock blocking & returns | `kb/13-stock-availability-and-blocking.md` |
| Current state & open items | `kb/12-handover-owner-context.md` |
| Git & Linux workflow | `kb/15-git-and-linux-workflow.md` |

# 03 — Apps & Architecture

## Django apps

| App | Key models / responsibility |
|---|---|
| `accounts` | `User` (custom), `CustomerAddress`, `PasswordResetRequest` |
| `suppliers` | `Supplier` (status: `approved`/`suspended`), `is_house_account` flag |
| `products` | `Product`, `ProductVariant`, `ProductVariantType`, `Category`, `ProductBundle`, `TierBundleRule`, `Wishlist` |
| `cart` | `Cart` (DB), `session_cart.py` (guest), floor-price check in `subtotal()` |
| `orders` | `Order`, `OrderItem`, `SupplierShipment` |
| `payments` | `Payment`, `PaymentInstalment`, `CommissionRule`, `RoleSettlement` |
| `admin_panel` | `SiteSettings` singleton, middleware, purge, runbook |
| `delivery` | `Delivery` model, DRF API (`OrderSerializer`, `OrderStatusUpdateSerializer`) |
| `distributors` | `Distributor` (shop), `Wholesaler`, stock models, `RestockRequest`, `DeliveryZone`, rewards |
| `stockist` | `Stockist`, `StockistInventory`, `StockistLooseStock`, `ProcessingCharge`, procurement |
| `transactions` | `ProductTransaction`, `RoleTransaction`, `OrderTransaction`, `VariantTransaction` |
| `support` | `Ticket` (bug/suggestion/other; open→in_progress→resolved→closed) |
| `rentals` | `RentalItem`, `RentalBooking`, `RentalBlock`, `Wallet`, `WalletTransaction` |

## URL map

| Prefix | App |
|---|---|
| `/` | `products.urls` (storefront home) |
| `/accounts/` | `accounts.urls` |
| `/supplier/` | `suppliers.urls` |
| `/cart/`, `/orders/`, `/payments/` | respective apps |
| `/admin-panel/` | `admin_panel.urls` |
| `/django-admin/` | Django built-in admin |
| `/delivery/`, `/support/`, `/stockist/`, `/transactions/` | respective apps |
| `/distributor/` | `distributors.urls` (shop tier) |
| `/wholesale/` | `distributors.wholesaler_urls` (wholesale tier) |
| `/rentals/` | `rentals.urls` |
| `/runbook/`, `/product-lifecycle/`, `/supplier-shipment/` | explainer views |

## Middleware stack

1. `SecurityMiddleware`
2. `WhiteNoiseMiddleware` (production only)
3. `SessionMiddleware`
4. `LocaleMiddleware`
5. `CommonMiddleware`
6. `CsrfViewMiddleware`
7. `AuthenticationMiddleware`
8. `RequestLoggingMiddleware` — one line per request to `logs/requests_*.log`
9. `DemoTransactionGuardMiddleware` — blocks POST to `/orders/`, `/payments/`, `/transactions/` in demo sessions
10. `AxesMiddleware` — login throttling
11. `MessageMiddleware`
12. `XFrameOptionsMiddleware`

## Context processors

- `lakrish_mart.context_processors.ui_config` — theme colour, brand name
- `cart.context_processors.cart_count` — cart item count in nav
- `accounts.context_processors.active_role` — `active_role`, `dark_mode`, `has_multiple_roles` (always False)
- `admin_panel.context_processors.site_branding` — `SiteSettings`

## Core data policies

- **No hard delete.** `is_deleted + deleted_at` on every deletable model.
- **One role per account.** Single-role policy enforced in `User.set_roles()`.
- **Single database.** Splitting across DBs breaks FK joins — explicitly rejected.
- **Shop isolation via managers.** `Product.objects` = shared catalogue only.
  `Product.all_objects` = escape hatch for the owning shop only.

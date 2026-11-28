# 05 — Features Catalogue

## Shop own-products

`/distributor/my-products/` — a shop adds its own goods, fully isolated from the
supply chain.

- `Product.owner_enterprise` FK marks ownership.
- `Product.objects` (default) hides them from everyone else; `Product.all_objects`
  is the escape hatch for the owning shop.
- Each shop gets a hidden in-house `Supplier` row (`is_house_account=True`) —
  data holder only, never a login.
- No supply chain: the price the shop types is the customer price. Never call
  `get_stockist_price` for own-products.

## Rentals (`rentals` app)

Rentable equipment inside each shop. Master switch: `SiteSettings.rentals_enabled`.
Off → all rent pages redirect home. In-flight bookings remain closeable.

- `Wallet` per (customer, distributor): real money (not reward points).
- `WalletTransaction.kind`: `load`, `rent_pay`, `shop_pay`, `rent_earn`, `refund`,
  `damage`, `adjust`.
- `RentalItem.owner_kind`: `shop`, `customer`, `distributor`.
- Day-granularity slots; per-unit calendar; no overbooking beyond quantity.
- Zero commission for customer-owned items. Shop-owned items redeemed directly.
- Lifecycle via `rentals/services.py::transition_booking(booking, action)`.
  States: `requested → confirmed → completed`. Side states: `rejected`, `cancelled`.
- `rentals/management/commands/settle_rentals.py` processes outstanding settlements.

## Reward points

`distributors/reward_models.py` / `distributors/rewards.py`

- `RewardConfig` per distributor: `points_earn_percent`, `min_points_to_redeem`,
  `max_redeem_percent`, `welcome_bonus_enabled`, `welcome_bonus_points`.
- `RewardPoints` per (customer, distributor): `balance`, `total_earned`, `total_redeemed`.
- `RewardTransaction.transaction_type`: `allocated`, `redeemed`, `adjusted`.
- 1 pt = ₹1. Auto-granted as % of distributor margin on delivery. Manual adjustments
  by the shop.
- Per-shop isolation: points in shop A are invisible in shop B.
- **Entirely separate from the rentals Wallet.**

## Direct supply

`Product.direct_supply=True` — stockist and Distributor earn nothing. Controlled
by the stockist at `/stockist/direct-supply/`. See `04a-pricing-pipeline.md`.

## Bundle supply chain

Each tier (stockist, Wholesaler) has global / supplier / product bundle settings.
See `10-bundle-supply-chain.md` for the full rules and code locations.

## Admin panel

Custom sidebar at `/admin-panel/`. Features:
- Soft-delete / restore / purge for users, suppliers, stockists, Distributors.
- Bulk actions on the Customers page (Enable, Disable, Delete, Assign marketplace).
- `SiteSettings` singleton (brand, tagline, rentals switch, demo settings,
  `account_hard_delete_after_days`).

## Removed features — do not reintroduce

- Supplier Earnings page (merged into Payments Center).
- Standalone Settlement History page (merged into Payments Center).
- Telegram bot feature.
- Multi-role accounts.

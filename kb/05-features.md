# 05 — Features Catalogue

## Shop own-products (`/distributor/my-products/`)

A shop lists its own goods — fully isolated from the supply chain.
- `Product.owner_enterprise` FK marks ownership.
- `Product.objects` hides them from all upstream surfaces.
- Each shop gets a hidden `Supplier` row (`is_house_account=True`) — data holder only, never a login.
- Price typed = customer price. No floor, no stockist charge, no Wholesaler margin.

## Supplier model notes

- `Supplier.objects` = real suppliers only (`is_house_account=False`). `Supplier.all_objects` includes house accounts.
- Status: `approved` or `suspended` only — never `active`.
- `use_global_shipment_mode` / `default_shipment_mode` overrides per-product shipment mode when on.
- `effective_shipment_mode(product)` and `effective_shipment_target(product)` are the resolution methods.

## Rent feature (app `rentals`)

Gated by `SiteSettings.rentals_enabled` (the ONLY global control).
Off → all rent pages redirect home. In-flight bookings stay closeable.

- Publishers: shop (live immediately), customer or Wholesaler (need shop approval).
- `RentalItem.owner_kind`: `shop`, `customer`, or `distributor`.
- Lifecycle: `rentals.services.transition_booking(booking, action)`.
- Wallet = **real money** per (customer, shop). Loaded by paying the shop cash.
  **Not reward points.** `credit_wallet()` / `debit_wallet()` in `rentals/services.py`.
- Zero commission: customer item → full rent to owner wallet. Shop item → redeemed. Wholesaler → recorded, settled offline.

## Reward points (app `distributors`)

- 1 pt = ₹1. Per (customer, shop). Configured via `RewardConfig` per shop.
- `RewardConfig` fields: `points_earn_percent`, `min_points_to_redeem`, `max_redeem_percent`, `welcome_bonus_enabled`, `welcome_bonus_points`.
- Auto-grant on delivery via `distributors.rewards.earn_points(order)`.
- Manual allocation via `allocate_points(distributor, customer, points)`.
- Redeem at checkout via `redeem_points(customer, distributor, points)`.
- **Completely separate from rental Wallet** — the two never mix.

## Delivery zones

`DeliveryZone` per shop: name, charge, free-delivery threshold, pincodes.
`CustomerZone` assigns a customer to a zone. If no zone, shop default charge applies.

## Support tickets (app `support`)

`Ticket` model: type (`bug`/`suggestion`/`other`), priority, status cycle
(`open→in_progress→resolved→closed`). Submitted by suppliers and distributors.

## Transactions audit trail (app `transactions`)

Event log models: `ProductTransaction`, `RoleTransaction`, `OrderTransaction`,
`OrderItemTransaction`, `VariantTransaction`. All reference the actor and
carry `old_value` / `new_value` JSON. Separate from `activity.log`.

## Removed features — never reintroduce

- Supplier Earnings page (merged into Payments Center)
- Standalone Settlement History page (merged into Payments Center)
- Telegram bot
- Multi-role accounts

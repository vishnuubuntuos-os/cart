# 21 — Cart & Checkout

## Two cart types

| Type | Model / file | Used for |
|---|---|---|
| **DB cart** | `cart.models.Cart` | Logged-in customers |
| **Guest cart** | `cart.session_cart` | Unauthenticated visitors |

Guest cart is stored in `request.session['guest_cart']` as `{str(variant_pk): quantity}`.
On login, the guest cart is merged into the DB cart.

## Price floor in cart

`Cart.subtotal(distributor)` and `Cart.unit_price(distributor)` both apply the floor:

```python
unit = max(distributor_selling_price, get_stockist_price(..., enterprise=distributor))
```

A customer is never charged below the shop's true cost — enforced at the cart level,
not just at checkout.

## Checkout flow (`orders/views.py`)

1. Load cart items for the customer.
2. For each line, determine stock source via `pick_upper_tier()`:
   - **Shop** has enough → `stock_source='shop'`
   - **Wholesaler** covers whole line → `stock_source='wholesaler'`
   - **Stockist** covers whole line → `stock_source='stockist'`
   - Fallback → `stock_source='supplier'`
3. Deduct stock from the source tier immediately.
4. Create `Order`, `OrderItem` rows. Create `Payment` (COD, status `pending`).
5. Create `SupplierShipment` per item (via signal in `orders/signals.py`).
6. Apply reward discount (`reward_discount` field on Order) if redeemed.
7. `transaction.on_commit` → triggers `auto_restock` check.

## Partial shipment

When `Distributor.allow_partial_shipment=True`:
- Available items ship immediately.
- Unavailable items are back-ordered (`fulfillment_status='backordered'`).
- `Order.is_partial_shipment = True`.

## Customer order edits (pending orders only)

- **Remove item** → `return_item_stock()` sends packs back to `stock_source`.
- **Reduce quantity** → returns the difference.
- **Increase quantity** → **refused**. Customer must place a new order.
- Only the customer can cancel. No other role has a cancel button.

## Cart context processor

`cart.context_processors.cart_count` injects `cart_count` into every template
(shows the badge count in the nav). Uses DB cart for logged-in users, session
cart for guests.

# 04a — Pricing Pipeline

## The price chain

```
Supplier price (ProductVariant.selling_price)
  + Stockist charges   (fixed ₹ and/or %; priority: product > supplier > global)
  + Wholesaler margin  (per_quantity: ₹/unit  OR  per_weight: ₹/kg — never a flat %)
  = Marketplace true cost (the FLOOR — customer price never goes below this)
  + Marketplace margin
  = Customer price     (clamped: min(sell, MRP), then max(sell, floor))
```

## Resolver

```python
from stockist.models import get_stockist_price, stockist_for

stockist = stockist_for(distributor)   # resolves shop → wholesaler → stockist
cost, breakdown = get_stockist_price(product, variant, stockist, enterprise=distributor)
# enterprise= adds the Wholesaler's margin; omit for upstream-only pricing
```

`stockist_for(marketplace)` follows: `shop.wholesaler.stockist` → falls back to
first active Stockist (single-stockist installs work with zero config).

## Special pricing rules

| Rule | Condition | Behaviour |
|---|---|---|
| **MRP cap** | `Product.show_mrp=True` | Customer price ≤ variant MRP; MRP < floor → floor wins |
| **Suggested price** | `Product.show_suggested_price=True` | Guidance only — soft warning, never enforced server-side |
| **Suggested ≥ supplier** | always | Form + `ProductVariantForm.clean` reject a suggested price below supplier price |
| **Own product** | `Product.owner_enterprise` set | No supply chain — price typed = customer price. Never call `get_stockist_price`. |
| **Direct supply** | `Product.direct_supply=True` | Stockist and Wholesaler earn nothing. `get_stockist_price` returns supplier price, empty breakdown. Stockist controls this flag. |
| **Floor clamp** | always | `Cart.subtotal()` and checkout both call `max(selling_price, floor)` |

## Wholesaler margin modes (`Wholesaler.margin_mode`)

- `per_quantity` — ₹ per unit/pack (default)
- `per_weight` — ₹ per kg

Applies on top of stockist cost only when `enterprise.wholesaler` is active.
Legacy `default_margin_percent` field exists but is no longer used in pricing.

## Stale price detection

When a supplier edits `ProductVariant.selling_price`, all `DistributorVariantPrice`
rows for that variant are marked `price_stale=True` via
`distributors.services.mark_distributor_prices_stale(variant_id, new_supplier_price)`.
The shop sees a "review prices" banner. `reconcile_stale_prices` management
command bulk-resolves them.

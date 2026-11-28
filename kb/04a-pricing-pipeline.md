# 04a — Price Pipeline

## How a price is built

Resolver: `stockist.models.get_stockist_price(product, variant, stockist, enterprise=None)`

```
Supplier price
  + Stockist charges   (priority: product > supplier > global)
  + Distributor margin (per-weight ₹/kg OR per-quantity ₹/unit — never a flat %)
  = Marketplace true cost (the FLOOR)
  + Marketplace margin
  = Customer price     (clamped: min(sell, MRP), then max(sell, floor))
```

`Wholesaler.margin_mode` is either `per_quantity` (₹/unit) or `per_weight` (₹/kg).

### Worked example (verified end-to-end)

Supplier ₹200 → +Stockist (₹15 fixed + 10%) = ₹235 → +Distributor margin ₹8/kg
= ₹243 (floor) → shop sells ₹250 (₹7 margin).

Trace: `stockist/test_price_flow_trace.py` (run with `-v2`).

## Special pricing rules

| Rule | Detail |
|------|--------|
| Floor enforcement | Customer price never goes below the shop's true cost. `max(entered, floor)`. |
| MRP cap | When `Product.show_mrp=True`, price never exceeds variant MRP. If MRP < floor, floor wins. |
| Suggested price | `Product.show_suggested_price=True` — guidance only, soft warning, never enforced. Mutually exclusive with MRP. |
| Suggested price ≥ supplier price | Enforced in `ProductVariantForm.clean`. |
| Own-product pricing | Shop types the price directly — no supply chain, no floor. Never call `get_stockist_price` for own-products. |
| Direct supply | `Product.direct_supply=True` — stockist and Distributor earn nothing. `get_stockist_price` returns supplier price with empty charge breakdown. Stockist controls this flag. |

## Global Pricing gate

A shop must configure Global Pricing once before its pricing and catalogue pages
unlock. Own-product shops are exempt (no supply chain).

## Stale prices

When a supplier edits `ProductVariant.selling_price`, `distributors/services.py`
`mark_distributor_prices_stale(variant_id, new_supplier_price)` marks all
`DistributorVariantPrice` rows as stale. Shops must re-confirm their prices.
`apply_max_percent_cap()` optionally clamps a new price to a max % over base.
Management command `reconcile_stale_prices` bulk-processes outstanding stale prices.

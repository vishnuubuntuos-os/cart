# 17 — Service Layer

Key service modules outside of views and models.

## distributors/services.py — Stale prices

Fired when a supplier edits a variant's selling price.

```python
from distributors.services import mark_distributor_prices_stale, apply_max_percent_cap

result = mark_distributor_prices_stale(variant_id, new_supplier_price=variant.selling_price)
# result = {'updated_count': N, 'variant_id': ...}

clamped = apply_max_percent_cap(base_price, candidate_price, cap_percent=10)
```

`clear_stale_flag_on_repricing(dvp, force=False)` — clears the stale flag when
a Distributor confirms the new price. Runs a 5% minimum-margin check unless
`force=True`. `DistributorVariantPrice` fields: `price_stale`, `stale_marked_at`,
`new_supplier_price`.

## distributors/shop_blocking.py — Wholesaler → Shop blocking

```python
from distributors.shop_blocking import block_for_shop_request, release_shop_request_block

block_for_shop_request(req)      # blocks WholesalerStock or WholesalerLooseStock
release_shop_request_block(req)  # releases when Distributor fills or forwards
```

`RestockRequest.wholesaler_blocked` flag tracks the block.
Covers packs (`WholesalerStock.blocked_quantity`) and loose grams
(`WholesalerLooseStock.blocked_grams`).

## orders/upstream_stock.py — Nearest-first checkout

```python
from orders.upstream_stock import pick_upper_tier, consume_upper, return_upper, tier_free, chain_free_for

pick_upper_tier(distributor, variant, quantity)   # → 'wholesaler', 'stockist', or None
consume_upper(tier, distributor, variant, qty)    # take packs at checkout
return_upper(tier, distributor, variant, qty)     # return on cancel/reduce
tier_free(distributor, variant, 'wholesaler')     # free packs at one tier
chain_free_for(distributor, variant)              # total free above shop
```

## orders/stock_return.py — Return stock to source

```python
from orders.stock_return import return_item_stock
return_item_stock(order, item, quantity)
```

Routes by `item.stock_source`:
- `'shop'` → `DistributorStock` / `DistributorStockBatch`
- `'wholesaler'` or `'stockist'` → `return_upper(tier, ...)`
- `'supplier'` → `ProductVariant.stock ↑` (or `master_stock_grams` for loose)

Logs via `act.stock(f'returned_to_{item.stock_source}', ...)`.

## stockist/supply_requests.py — Restock requests with blocking

| Function | Purpose |
|----------|---------|
| `create_supplier_request(stockist, variant, qty)` | Blocks `ProductVariant.blocked_stock` |
| `create_wholesaler_request(wholesaler, stockist, variant, qty)` | Blocks `StockistInventory.blocked_quantity` |
| `release_supplier_block(variant_pk, qty)` | Releases block on reject or ship |
| `release_wholesaler_block(stockist, variant_pk, qty)` | Releases block on reject or deliver |
| `block_loose(stockist, product, grams)` | Blocks `StockistLooseStock.blocked_grams` |
| `release_loose(stockist, product, grams)` | Releases loose block |

Each `create_*` raises `RequestBlocked(available, label)` when free stock is short.

## products/stock_display.py

`attach_downstream_stock(products_qs, stockist, wholesaler=None, distributor=None)`
annotates a queryset with downstream stock counts for the suspended-supplier
cascade and admin stock views. Bundle chain: `products/bundle_chain.py`. See `kb/10`.

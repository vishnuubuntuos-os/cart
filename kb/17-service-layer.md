# 17 — Service Layer & Stock Helpers

## `distributors/services.py`

```python
mark_distributor_prices_stale(variant_id, new_supplier_price=None)
# → Sets price_stale=True on all DistributorVariantPrice rows for a variant.
# → Called automatically by ProductVariant.save() when price changes.
# → Returns {'updated_count': N}

apply_max_percent_cap(base_price, candidate_price, cap_percent=None)
# → Clamps candidate_price to base * (1 + cap/100). Returns candidate if cap=None or <=0.
```

## `stockist/supply_requests.py`

```python
create_supplier_request(stockist, variant, quantity, note='', loose_supply=False)
# → Blocks ProductVariant.blocked_stock += quantity (select_for_update)
# → Raises RequestBlocked(available, label) if quantity > available_stock

create_wholesaler_request(wholesaler, stockist, variant, quantity, **fields)
# → Blocks StockistInventory.blocked_quantity += quantity
# → Raises RequestBlocked if quantity > free_quantity
```

`RequestBlocked` is a `ValueError` subclass with `.available` and `.label` attrs.

## `distributors/shop_blocking.py`

```python
block_for_shop_request(req)
# → Called when a shop RestockRequest reaches status 'awaiting_stock'
# → Packs: WholesalerStock.blocked_quantity += quantity_requested
# → Loose: WholesalerLooseStock.blocked_grams += loose_grams
# → Sets RestockRequest.wholesaler_blocked = True
# → Returns False if wholesaler has no free stock (request stays unblocked)

release_shop_request_block(req)
# → Reverses the block. Called on fill from stock OR on forward to stockist.
```

## `orders/upstream_stock.py`

```python
pick_upper_tier(distributor, variant, quantity)
# → Returns 'wholesaler', 'stockist', or None (use supplier path)
# → 'wholesaler' wins if wholesaler.free_quantity >= quantity
# → 'stockist' wins if stockist.free_quantity >= quantity

tier_free(distributor, variant, tier)
# → Returns free packs at 'wholesaler' or 'stockist' tier

consume_upper(distributor, variant, quantity, tier)
# → Deducts from WholesalerStock or StockistInventory

return_upper(tier, distributor, variant, quantity)
# → Returns packs to wholesaler or stockist on customer cancel/reduce
```

## `orders/stock_return.py`

```python
return_item_stock(order, item, quantity)
# → Routes return by item.stock_source:
#   'wholesaler' / 'stockist' → return_upper()
#   'shop' → creates a new DistributorStockBatch (FIFO)
#   'supplier' → increments ProductVariant.stock (or master_stock_grams for loose)
```

## `products/bundle_chain.py`

```python
tier_code(entity)        # → 'supplier', 'stockist', 'wholesaler', 'marketplace'
effective_seller(buyer)  # → the entity that sells to buyer (skips no-buffer distributors)
rule_mode(seller, product)  # → 'singles', 'bundle_only', or 'forward'
required_multiple(buyer, product)  # → int, the bundle step size buyer must order in
routes_via_wholesaler(distributor)  # → True if shop requests wait at the Distributor
```

Rule priority: product row → supplier row → global row → default `singles`.

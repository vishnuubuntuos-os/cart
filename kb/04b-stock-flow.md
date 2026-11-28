# 04b — Stock Flow

## Where stock lives

| Tier | Model / field | Free stock |
|---|---|---|
| Supplier | `ProductVariant.stock` | `available_stock` = `stock - blocked_stock` |
| Stockist | `StockistInventory.quantity` | `free_quantity` = `quantity - blocked_quantity` |
| Wholesaler | `WholesalerStock.quantity` | `free_quantity` = `quantity - blocked_quantity` |
| Marketplace | `DistributorStock.quantity` (FIFO batches) | `quantity` (no block field) |
| Loose (grams) | `StockistLooseStock`, `WholesalerLooseStock`, `DistributorLooseStock` | `free_grams` = `quantity_grams - blocked_grams` |

## The stock rule (owner-approved)

1. **Increase only via delivery.** Stock rises only when a restock request or
   order is marked delivered. Exceptions: suppliers set their own stock freely;
   shop own-product stock has a free "Set" control.
2. **Manual edits only reduce.** A tier's save is rejected if the new value is
   higher than current. Enforced at the view level.
3. **Requests block immediately.** A pending request blocks packs/grams at the
   tier above at creation time — not at delivery.
4. **Two requests cannot take the same free packs.** The second is refused with
   a "X free" message. See `stockist/supply_requests.py::RequestBlocked`.
5. **Customer lines.** Only the customer can cancel or reduce a pending order.
   Packs return to `OrderItem.stock_source`. Customer cannot increase quantity.

## Nearest-first checkout (`orders/upstream_stock.py`)

Customer line is filled from the nearest tier covering the **whole** line:

```
Shop stock → Wholesaler free stock → Stockist free stock → Supplier free stock
```

`pick_upper_tier(distributor, variant, quantity)` returns `'wholesaler'`,
`'stockist'`, or `None` (falls to supplier path). `OrderItem.stock_source`
records which tier gave the stock: `shop`, `wholesaler`, `stockist`, `supplier`.

## Auto-restock

Triggers file a restock **request** — never add stock directly. One open request
per variant per tier. Runs in `stockist/auto_restock.py` (`check_stockist`,
`check_wholesaler`, `check_marketplace`). Guards: `auto_restock_max_price` and
`auto_restock_exempt` per row. Add to cron: `0 6 * * *`.

## Blocking helpers

| Function | File | What it does |
|---|---|---|
| `create_supplier_request()` | `stockist/supply_requests.py` | Blocks `ProductVariant.blocked_stock` |
| `create_wholesaler_request()` | `stockist/supply_requests.py` | Blocks `StockistInventory.blocked_quantity` |
| `block_for_shop_request()` | `distributors/shop_blocking.py` | Blocks `WholesalerStock.blocked_quantity` or `WholesalerLooseStock.blocked_grams` |
| `release_shop_request_block()` | `distributors/shop_blocking.py` | Releases the block on forward or fill |
| `return_item_stock()` | `orders/stock_return.py` | Returns packs to `stock_source` tier on customer cancel/reduce |

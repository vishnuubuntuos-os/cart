# 04b — Stock Flow

## Stock counts per tier

| Tier | Table | Column |
|------|-------|--------|
| Supplier (source) | `ProductVariant` | `stock` / `blocked_stock` |
| Stockist | `StockistInventory` | `quantity` / `blocked_quantity` |
| Wholesaler (Distributor) | `WholesalerStock` | `quantity` / `blocked_quantity` |
| Shop (Marketplace) | `DistributorStock` | FIFO batches via `DistributorStockBatch` |

Free stock = stock − blocked. `free_quantity` / `free_grams` are properties.

## The stock rule

Manual stock edits may only **reduce**. Stock only increases through a delivered
restock request or order.

**Exceptions (sources — free both ways):**
- Suppliers set their own stock freely.
- A shop's own-product stock has a free "Set" control (the shop is its own source).

## Blocking

A restock request blocks packs at the supplying tier immediately:
- Supplier → Stockist: `ProductVariant.blocked_stock ↑` via `stockist/supply_requests.py::create_supplier_request`.
- Stockist → Wholesaler: `StockistInventory.blocked_quantity ↑` via `create_wholesaler_request`.
- Wholesaler → Shop: `WholesalerStock.blocked_quantity ↑` via `distributors/shop_blocking.py`.

Loose (grams) blocking mirrors packed: `StockistLooseStock.blocked_grams`,
`WholesalerLooseStock.blocked_grams`. Functions: `block_loose` / `release_loose`.

Rejecting a request releases its block. Shipping/delivering releases the block
and lowers stock together.

## Nearest-first checkout

`orders/upstream_stock.py::pick_upper_tier(distributor, variant, quantity)`

Order: Shop → Wholesaler → Stockist → Supplier. The first tier whose free stock
covers the **whole line** is used. `consume_upper()` takes the packs; `return_upper()`
puts them back on cancel or reduce.

`OrderItem.stock_source` choices: `shop`, `wholesaler`, `stockist`, `supplier`.

## Auto-restock

`stockist/management/commands/auto_restock.py` and `stockist/auto_restock.py`:
- Triggers after manual reduce, after checkout, on settings save.
- Files a restock **request** (never adds stock directly).
- One open request per variant. Respects `auto_restock_max_price` and `auto_restock_exempt`.

## No-buffer policy

`Wholesaler.no_buffer_stock` field. When ON:
- The Wholesaler keeps no stock and has no restock option.
- Shop requests go straight to the Stockist.
- Controlled by `products/bundle_chain.py::routes_via_wholesaler()`.

## FIFO

Shop stock is consumed batch-first by `consume_stock_fifo(distributor, variant, qty_needed)`.
Loose stock uses `select_for_update()` before deducting.

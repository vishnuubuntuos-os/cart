# 13 — Stock Availability, Blocking and Returns

**Source of truth for stock rules.** See also `04b-stock-flow.md` for tables
and code locations. Last updated: 2026-11-20.

## 1. The chain and counts

| Tier | Table | Column(s) |
|------|-------|-----------|
| Supplier | `ProductVariant` | `stock` / `blocked_stock` |
| Stockist | `StockistInventory` | `quantity` / `blocked_quantity` |
| Wholesaler | `WholesalerStock` | `quantity` / `blocked_quantity` |
| Shop | `DistributorStock` | FIFO batches |

Loose (grams): `StockistLooseStock.blocked_grams`, `WholesalerLooseStock.blocked_grams`.

Free stock = stock − blocked (`free_quantity`, `free_grams` properties).

## 2. Owner-approved rules

1. A tier orders only up to the **free stock** of the tier above.
2. A request blocks packs at once at the supplying tier.
3. Two requests cannot take the same free packs. The second is refused with a
   count of free packs remaining.
4. Checkout fills a customer line from the nearest tier with enough free stock:
   shop → wholesaler → stockist → supplier. Code: `orders/upstream_stock.py`.
5. Customer may reduce quantity or remove an item on a pending order. Removed
   packs return to `OrderItem.stock_source`. Customer **cannot increase** quantity.
6. Only the customer can cancel. No other role has a cancel action on orders.
7. Zero free stock means hidden from ordering and restock lists.
8. Delivery is refused when the sender does not have enough packs.
9. No-buffer ON: Wholesaler keeps no stock; shop requests go straight to Stockist.

## 3. Status by rule

| Rule | Status |
|------|--------|
| Supplier → Stockist blocking | ✅ Built — `stockist/supply_requests.py::create_supplier_request` |
| Stockist → Wholesaler blocking (packs) | ✅ Built — `create_wholesaler_request` |
| Stockist → Wholesaler blocking (loose) | ✅ Built — `block_loose` / `release_loose` |
| Wholesaler → Shop blocking (packs + loose) | ✅ Built — `distributors/shop_blocking.py` |
| Nearest-first checkout | ✅ Built — `orders/upstream_stock.py::pick_upper_tier` |
| Returns to stock_source | ✅ Built — `orders/stock_return.py` |
| Customer cannot increase qty | ✅ Built — `orders/views.py::order_edit` |
| Only customer cancels | ✅ Built — distributor cancel button removed |
| Zero free stock hidden from customer page | ✅ Built — `products/views.py::_orderable` |
| No-buffer hides Distributor restock | ✅ Built — form + server refusal |
| Delivery refused when sender is short | ✅ Built — `stockist/views.py` |

## 4. Known gap — nearest-first is not yet request-and-confirm

**CORRECTION (2026-11-20):** The build takes packs from the upper tier directly
at checkout. The owner's rule is: block packs at the nearest tier with free stock,
create a request to that tier, wait for its confirmation, then fill the order.

The request-and-confirm step and an Auto switch (default OFF) are not built yet.
See section 5.

## 5. Open items (not built)

- **Hold + request + confirm** at each tier before packs move.
- **Auto switch** per role — when ON, system auto-confirms if free stock is enough.
- **Who sees a customer order** — Stockist list uses order-level source; orders
  filled by Distributor still appear to Stockist. Bug.
- **Full checkout integration test** (web pages, not just views).
- **7-day zero-stock hide** on customer page — owner approved immediate hiding;
  7-day rule needs a "stock became zero" timestamp (not stored yet).

## 6. Migrations applied

- `products 0039` — `productvariant_blocked_stock`
- `orders 0016` — `orderitem_stock_source`
- `stockist 0009` — `stockistinventory_blocked_quantity`
- `distributors 0044`, `orders 0017` — nearest-first
- `stockist 0010`, `distributors 0045` — loose blocking

All applied to `db.sqlite3` with backups. Old orders default `stock_source='supplier'`.

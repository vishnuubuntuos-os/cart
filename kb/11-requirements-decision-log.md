# 11 — Requirements and Decision Log

> Detailed owner session history lives in `../PROJECT_NOTES.md`.
> This file is a condensed reference of key decisions with their code locations.
> Start with `12-handover-owner-context.md` for current state and open items.

## Key decisions (newest last)

| Date | Decision | Code / doc |
|------|---------|-----------|
| 2026-11-17 | Product units: `g`, `kg`, `ml`, `l`, `qty`. Filter reads `UNIT_CHOICES` automatically. | `Product.UNIT_CHOICES` |
| 2026-11-17 | Stock stored in grams. kg/g are separate filter choices. 50 g rule for kg filter group. | `products/stock_unit.py` |
| 2026-11-17 | Bundle chain: each tier has global/supplier/product settings. Modes: Singles allowed, Bundle only, Follow upstream. | `products/bundle_chain.py`, `kb/10` |
| 2026-11-17 | Bundle is a count — not a separate stock. 30 loose units = 3 bundles of 10. | `kb/10` |
| 2026-11-17 | No-buffer switch covers both pack and loose restock. | `Wholesaler.no_buffer_stock` |
| 2026-11-17 | Pack requests now wait at the Distributor (old: went straight to stockist). No-buffer turns this off. | `distributors/views.py` |
| 2026-11-17 | Supplier status: only `approved` or `suspended`. Never `active`. | `products/views.py::_product_qs` |
| 2026-11-17 | Multi-select bulk actions on admin Customers page. | `admin_panel/views.py::customer_bulk_action` |
| 2026-11-18 | Variant count on admin Products page: live variant types and live packs only. | `admin_panel/views.py::product_list` |
| 2026-11-18 | Customer count on admin Distributors page: excludes the shop's own login. | `admin_panel/views.py::distributor_list` |
| 2026-11-18 | Stock-unit filter: 50 g rule. Pack-size filter follows stock-unit filter. | `products/stock_unit.py` |
| 2026-11-18 | Blocking at every tier. Free stock = stock − blocked. Request blocks packs at once. | `kb/13`, `stockist/supply_requests.py` |
| 2026-11-18 | Only the customer can cancel. Distributor cancel button removed. | `distributors/views.py` |
| 2026-11-18 | Cancel/reduce returns packs to the tier that gave them (`stock_source`). | `orders/stock_return.py` |
| 2026-11-18 | Delivery takes packs out of the sender's stock. Refused if sender is short. | `stockist/views.py` |
| 2026-11-18 | Log every action everywhere. Request log + activity log. | `admin_panel/middleware.py`, `activity_logger.py` |
| 2026-11-20 | Migrations applied to db.sqlite3 (blocking, nearest-first). Backups kept. | `kb/13` section 6 |
| 2026-11-20 | No-buffer ON: Distributor keeps no stock, restock form hidden, server refuses restock. | `kb/10`, `kb/13` rule 9 |
| 2026-11-20 | Customer quantity increase: refused. Place a new order for extra packs. | `orders/views.py::order_edit` |
| 2026-11-20 | Nearest-first checkout built: shop → wholesaler → stockist → supplier. | `orders/upstream_stock.py` |
| 2026-11-20 | Distributor-to-shop blocking built. | `distributors/shop_blocking.py` |
| 2026-11-20 | Customer page: no Out of Stock badge. Product hidden immediately when nothing is free. | `products/views.py::_orderable` |
| 2026-11-20 | Loose blocking built: `StockistLooseStock.blocked_grams`, `WholesalerLooseStock.blocked_grams`. | `stockist/supply_requests.py`, `distributors/shop_blocking.py` |
| 2026-11-20 | CORRECTION: nearest-first takes stock directly. Owner's intended rule is block + request + confirm. Not built yet. | `kb/13` section 8 |
| 2026-11-20 | Hold, request, confirm rule: each tier confirms before packs move. Auto switch (OFF by default). | `kb/13` section 9 — not built |

## Plan changes (summarised)

- **Bundle routing**: originally a stockist without a bundle flag passed bundle
  orders to the supplier. Changed to bottom-up search through each tier's stock.
- **Pack requests**: originally went straight to the stockist. Now wait at the
  Distributor unless no-buffer is ON.
- **Nearest-first**: currently takes packs immediately. Needs to block + request +
  confirm instead.
- **Customer quantity increase**: originally would take extra stock. Changed to
  "refuse and ask for a new order".

## Standing rules

- Back up `db.sqlite3` before every migration or delete.
- Show the owner the target database name before any destructive step.
- Record every owner request and answer here and in `PROJECT_NOTES.md`.
- Mark every change of plan as **PLAN CHANGE**.

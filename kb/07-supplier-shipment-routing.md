# 07 — Supplier Shipment Routing

How a supplier hands a product into the supply chain, and how it can skip tiers.

## Settings

| Setting | Field | Choices |
|---------|-------|---------|
| Ships to | `Product.delivery_target` | `stockist` (default), `distributor`, `shop`, `customer` |
| Handover per product | `Product.shipment_mode` | `collect`, `send` |
| Global handover | `Supplier.default_shipment_mode` + `Supplier.use_global_shipment_mode` | `collect`, `send` |

When `use_global_shipment_mode` is on, the global mode overrides every product's
own `shipment_mode`. It re-asserts on all still-awaiting lines when the supplier
toggles it.

**collect** — target party picks it up. **send** — supplier dispatches and records
transhipment details. Receiver bears the freight cost (`SupplierShipment.receiver_pickup_charge`).

## Skip-tier rule

A skipped level never sees the order and is never notified.

| `delivery_target` | Stockist | Distributor | Shop | Customer |
|---|---|---|---|---|
| `stockist` | ✅ | ✅ later | ✅ later | ✅ final |
| `distributor` | ❌ | ✅ first | ✅ later | ✅ final |
| `shop` | ❌ | ❌ | ✅ first | ✅ final |
| `customer` | ❌ | ❌ | ❌ | ✅ direct |

Stockist skip-filter lives in `stockist/views.py::order_list`.

## SupplierShipment record

One row per `OrderItem`, created by `orders/signals.py` on save.

Key fields: `order_item`, `supplier`, `target` (snapshot), `mode` (snapshot),
`status`, `issue_reason`, `dispatched_to_name`, `carrier`, `tracking_reference`,
`confirmed_at`, `dispatched_at`, `received_at`.

Status flow:
```
Awaiting → Ready → Dispatched   (send)
Awaiting → Ready → Received     (collect)
Awaiting → Delayed → Ready
Awaiting → Unavailable ──(within 120 min)──▶ Awaiting (undo)
Unavailable ──(after 120 min)──▶ Resume requested → shop confirms → Awaiting
```

`SupplierShipment.UNAVAILABLE_UNDO_MINUTES` = 120.

## What the supplier sees

`/supplier/orders/` — per-order/per-line requests grouped under each Order #.
Features: "What to pack" summary, global-mode switch, filters, status tabs,
pagination (15/page), bulk "Mark selected ready" and "Dispatch N together",
per-line actions (Mark ready, Report delay, Can't supply, undo).

## Activity log events

`SUPPLIER_CONFIRMED`, `SUPPLIER_DISPATCHED`, `SUPPLIER_DELAYED`,
`SUPPLIER_UNAVAILABLE` — written to `logs/activity.log`.

## Files

| File | Role |
|------|------|
| `products/models.py` | `delivery_target`, `shipment_mode` fields |
| `orders/models.py` | `SupplierShipment` model |
| `orders/signals.py` | Creates `SupplierShipment` on `OrderItem` save |
| `suppliers/views.py` | Orders view, `_ensure_shipment`, confirm/dispatch |
| `stockist/views.py` | Skip-tier filter in `order_list` |

Interactive explainer at `/supplier-shipment/`.

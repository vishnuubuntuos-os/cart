# 18 — Payments, Commission & Procurement

## Payment flow (COD only)

New orders use COD (`payment_method='cod'`). Legacy `upi`/`card` values exist
for old rows but are never created.

- `Payment` — one per order. `amount_collected` accumulates across delivery batches.
  When `amount_collected >= amount` → status flips to `paid`.
- `PaymentInstalment` — one per delivery batch. Records which items were delivered
  and how much cash was collected. Items link back via `OrderItem.delivery_instalment`.

## Commission rules (`payments/models.py`)

```python
resolve_commission(product, supplier, selling_price)
# Returns (rate_percent, fixed_amount, rule_type_used)
# Priority: product > supplier > overall > no_rule (returns 0, None, 'no_rule')
```

| `CommissionRule.rule_type` | Basis |
|---|---|
| `overall` | Global default % |
| `supplier` | Per-supplier % |
| `product` | Per-product flat % |
| `product_price` | Per-product fixed ₹ amount |
| `product_weight` | Per-product fixed ₹ per unit weight |

## Settlements (`RoleSettlement`)

Auto-created on delivery/payment. Two stages:

| `stage` | Who pays whom |
|---|---|
| `distributor_to_stockist` | Shop pays Stockist |
| `stockist_to_supplier` | Stockist pays Supplier |

Status cycle: `pending → submitted → confirmed` (or `disputed → cancelled`).

## Procurement (Stockist ↔ Supplier, `stockist/procurement_models.py`)

Tracks what the Stockist owes the Supplier — independent of customer orders.

- `StockistSupplierAccount` — running totals per (stockist, supplier): `total_invoiced`, `total_paid`, `balance_due`, `excess_credit`.
- `ProcurementInvoice` — one invoice per stock purchase.
- `ProcurementPayment` — one payment record (can cover multiple invoices).
- `auto_allocate()` — FIFO allocation of a payment across unpaid invoices. Overpayment → `excess_credit` applied to next invoice automatically.
- `refresh_from_invoices()` — recomputes totals from scratch (use after bulk changes).

## Delivery API (DRF, `delivery/`)

- `OrderSerializer` — id, customer_name, total_amount, status, address, phone, notes, created_at.
- `OrderStatusUpdateSerializer` — status field only.
- Auth: Token or Session. Default permission: `IsAuthenticated`.

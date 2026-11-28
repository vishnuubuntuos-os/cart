# 18 — Payments and Commission

## CommissionRule model (`payments/models.py`)

Flexible platform commission. Rules evaluated in priority order:

| `rule_type` | Applies to | Rate field |
|-------------|-----------|-----------|
| `overall` | Global default | `rate` (%) |
| `supplier` | One supplier | `rate` (%) |
| `product` | One product, flat % | `rate` (%) |
| `product_price` | One product, ₹ amount | `fixed_amount` |
| `product_weight` | One product, ₹/unit | `fixed_amount` |

```python
from payments.models import resolve_commission

rate, fixed, rule_type = resolve_commission(product, supplier, selling_price)
# Priority: product > supplier > overall
# Returns (0, None, 'no_rule') when nothing is configured.
```

## Payment model

`Payment.METHOD_CHOICES`: `cod` (active), `upi` (legacy), `card` (legacy).
New orders are always COD.

`Payment.STATUS_CHOICES`: `pending`, `partially_collected`, `collected`, `settled`.

## RoleSettlement model

Auto-created on delivery/payment with exact math between adjacent tiers:
shop → stockist, stockist → supplier. Surfaced in the **Payments Center**
(`/payments/center/`).

## Procurement — Stockist ↔ Supplier (`stockist/procurement_models.py`)

Entirely independent of customer orders. Flow:
1. Stockist creates a `ProcurementInvoice` when buying stock from a supplier.
2. Records a `ProcurementPayment` when paying.
3. `auto_allocate()` distributes payment FIFO across unpaid invoices.
4. Overpayment → `StockistSupplierAccount.excess_credit` (applied to next invoice).

Key models:

| Model | Purpose |
|-------|---------|
| `StockistSupplierAccount` | Running balance per stockist+supplier pair |
| `ProcurementInvoice` | One purchase invoice. Status: `open`, `partial`, `paid`, `cancelled` |
| `ProcurementPayment` | One payment record |
| `ProcurementPaymentAllocation` | FIFO split of a payment across invoices |

`StockistSupplierAccount.refresh_from_invoices()` — recomputes totals from scratch.

## Settlements

Settlements are auto-created on delivery/payment with exact math. The Payments
Center (`/payments/center/`) shows active settlements and a "Completed Settlements"
section. The old standalone Settlement History page was merged here and must not
be reintroduced.

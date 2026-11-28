# 16 — Activity Logger

`lakrish_mart/activity_logger.py` — `act` singleton. Import and call from views,
signals, and services.

```python
from lakrish_mart.activity_logger import act
```

## Methods

| Method | Signature | Logged to |
|--------|-----------|-----------|
| `act.order()` | `(event, *, order, by=None, detail='')` | `activity.log` |
| `act.payment()` | `(event, *, order, amount=None, by=None, detail='')` | `activity.log` |
| `act.user()` | `(event, *, user, by=None, detail='')` | `activity.log` |
| `act.product()` | `(event, *, product, by=None, detail='')` | `activity.log` |
| `act.stock()` | `(event, *, variant=None, product=None, qty, by=None, detail='')` | `activity.log` |
| `act.price()` | `(event, *, product_name, variant_label, shop, old, new, floor, by=None)` | `activity.log` |
| `act.cart()` | `(event, *, user, variant=None, qty=None, detail='')` | `activity.log` |
| `act.auth()` | `(event, *, username, role='', ip='', detail='')` | `activity.log` |
| `act.info()` | `(msg)` | `activity.log` |
| `act.warn()` | `(msg)` | `activity.log` |
| `act.error()` | `(msg, exc=None)` | `activity.log` |

## Log format examples

```
ORDER  | ORDER_CONFIRMED          | #42 | status=confirmed | total=Rs.266 | shop=Anna Nagar | cust=9100000033 | by=9100000033(customer)
STOCK  | TAKEN_FROM_WHOLESALER    | Rice [1 kg] | qty_change=+3 | stock_now=27 | by=system
AUTH   | LOGIN_FAILED             | 9000000005 | role= | ip=127.0.0.1
```

## Usage patterns

```python
# Order event
act.order('confirmed', order=order, by=request.user)

# Stock taken from upper tier at checkout
act.stock('taken_from_wholesaler', variant=item.variant, qty=qty,
          detail=f'shop {distributor.company_name}')

# Stock returned on cancel/reduce
act.stock(f'returned_to_{item.stock_source}', variant=item.variant,
          qty=quantity, by=order.customer, detail=f'order #{order.pk}')

# User event
act.user('registered', user=user, detail='via invite LAA43JSG')

# Bulk action
act.info('CUSTOMER_BULK | DONE | applied=5 skipped=0')
```

## Log file

`logs/activity.log` — rotating, max 10 MB, 5 backups.
Logger name: `'activity'` (use `logging.getLogger('activity')` for raw access).
Never log passwords, tokens, or full PII.

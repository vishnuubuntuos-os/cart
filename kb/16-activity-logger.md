# 16 — Activity Logger

## Import

```python
from lakrish_mart.activity_logger import act
```

The `act` singleton writes to `logs/activity.log` via `logging.getLogger('activity')`.

## Methods

```python
act.order(event, *, order, by=None, detail='')
# → ORDER | EVENT | #id | status=.. | total=Rs.. | shop=.. | cust=.. | by=..

act.payment(event, *, order, amount=None, by=None, detail='')
# → PAYMENT | EVENT | order=#id | pay_status=.. | collected=Rs../Rs..

act.user(event, *, user, by=None, detail='')
# → USER | EVENT | username | role=.. | shop=.. | by=..

act.product(event, *, product, by=None, detail='')
# → PRODUCT | EVENT | #id "name" | status=.. | cat=.. | sup=.. | by=..

act.stock(event, *, variant=None, product=None, qty, by=None, detail='')
# → STOCK | EVENT | product [variant] | qty_change=+/-N | stock_now=.. | by=..

act.price(event, *, product_name, variant_label, shop, old, new, floor, by=None)
# → PRICE | EVENT | product [variant] | shop=.. | floor=.. | old→new | by=..

act.cart(event, *, user, variant=None, qty=None, detail='')
# → CART | EVENT | user | product [variant] qty=N

act.auth(event, *, username, role='', ip='', detail='')
# → AUTH | EVENT | username | role=.. | ip=..

act.info(msg)   # → INFO  | msg
act.warn(msg)   # → WARN  | msg
act.error(msg, exc=None)  # → ERROR | msg | exc
```

## Usage examples

```python
act.order('confirmed', order=order, by=request.user)
act.stock('reduced', variant=v, qty=-2, by=request.user, detail='offline sale')
act.user('registered', user=user, detail=f'via invite {code}')
act.stock(f'returned_to_{item.stock_source}', variant=item.variant,
          qty=quantity, by=order.customer, detail=f'order #{order.pk}')
act.stock(f'taken_from_wholesaler', variant=variant, qty=qty, by='checkout')
```

## Security rules

- Never log passwords, tokens, card numbers, or CSRF values.
- Free-text fields log a **count only** (e.g. `address_chars=42`), not the text.
- Sensitive POST fields are shown as `***` in `RequestLoggingMiddleware`.

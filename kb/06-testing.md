# 06a — Testing

## Running tests

```bash
python3 manage.py test                              # full suite
python3 manage.py test stockist                     # one app
python3 manage.py test suppliers.test_stock_and_bundles  # one file
python3 manage.py test stockist --verbosity=2       # verbose
python3 manage.py test --keepdb                     # reuse test DB
```

Password hashing is switched to MD5 during tests automatically (`settings.py`).

## Test factory

```python
from accounts.factories import build_world, login_as

world = build_world()
# world.supplier, world.stockist, world.wholesaler, world.distributor
# world.customer, world.sup_user, world.stock_user, world.dist_user, world.admin_user

login_as(self.client, world.admin_user)
```

Always use `build_world()`. Never create users/suppliers/stockists manually in tests.

## Test file locations

| App | File(s) |
|-----|---------|
| `accounts` | `accounts/tests.py` |
| `suppliers` | `suppliers/tests.py`, `test_stock_and_bundles.py`, `test_out_of_stock_visibility.py`, `test_pack_filter.py`, `test_stock_excel.py`, `test_stock_page_layout.py`, `test_unique_product_names.py` |
| `products` | `products/tests.py`, `test_bundle_chain.py` (22 tests), `test_deleted_hidden.py`, `test_search.py`, `test_storefront_supplier_status.py`, `test_verified_purchase.py` |
| `stockist` | `stockist/tests.py`, `test_price_flow_trace.py`, `test_blocking_and_returns.py`, `test_loose_blocking.py` (5 tests) |
| `orders` | `orders/test_nearest_first.py` (11 tests), `test_stock_flow_e2e.py`, `test_shop_stock_checkout.py` |
| `distributors` | `distributors/tests.py` |
| `transactions` | `transactions/tests.py` |
| `rentals` | `rentals/tests.py` |
| `admin_panel` | `admin_panel/tests.py`, `test_customer_bulk.py`, `test_distributor_list_counts.py`, `test_product_variant_count.py` |
| `delivery` | `delivery/test_api.py` |
| `smoke` | `lakrish_mart/test_smoke.py` — walks every resolvable URL as all 7 roles; fails on 5xx |

## What to test for every new feature

1. **Happy path** — action succeeds and DB state is correct.
2. **Role gate** — wrong role gets 302 or 403, never the page.
3. **Domain invariant** — if the feature touches stock, pricing, or orders, assert
   the invariant holds.
4. **Soft-delete visibility** — deleted rows hidden from default manager, visible
   via `all_objects` / admin.

## Debugging the price pipeline

```bash
python3 manage.py test stockist.test_price_flow_trace --verbosity=2
```

## Debugging N+1 queries

```python
from django.test.utils import CaptureQueriesContext
from django.db import connection

with CaptureQueriesContext(connection) as ctx:
    response = self.client.get('/some/url/')
print(len(ctx.captured_queries))
```

# 06 — Testing

## Running tests

```bash
python3 manage.py test                       # full suite
python3 manage.py test stockist              # one app
python3 manage.py test orders.test_nearest_first  # one file
python3 manage.py test --keepdb              # reuse test DB (faster)
python3 manage.py test --verbosity=2         # show each test name
```

MD5 password hasher is auto-enabled during tests (set in `settings.py`).

## Factory — always use this, never create users manually

```python
from accounts.factories import build_world, login_as, make_category, make_shared_product

world = build_world()
# world.admin, world.stockist, world.stockist_user
# world.wholesaler, world.wholesaler_user
# world.supplier, world.supplier_user
# world.shop_a / shop_a_user, world.shop_b / shop_b_user
# world.customer_a (shop_a), world.customer_b (shop_b)
# world.shared_product, world.shared_variant

login_as(self.client, world.shop_a_user)
```

## Test files by area

| Area | File(s) |
|---|---|
| Accounts / roles | `accounts/tests.py` |
| Products | `products/tests.py`, `test_deleted_hidden.py`, `test_search.py`, `test_storefront_supplier_status.py`, `test_verified_purchase.py` |
| Suppliers | `suppliers/tests.py`, `test_stock_and_bundles.py`, `test_out_of_stock_visibility.py`, `test_pack_filter.py`, `test_stock_excel.py`, `test_stock_page_layout.py`, `test_unique_product_names.py` |
| Stockist | `stockist/tests.py`, `test_price_flow_trace.py`, `test_blocking_and_returns.py`, `test_loose_blocking.py` |
| Distributors | `distributors/tests.py` |
| Orders | `orders/tests.py`, `test_stock_flow_e2e.py`, `test_nearest_first.py`, `test_shop_stock_checkout.py` |
| Payments | `payments/tests.py` |
| Rentals | `rentals/tests.py` |
| Admin panel | `admin_panel/tests.py`, `test_customer_bulk.py`, `test_distributor_list_counts.py`, `test_product_variant_count.py` |
| Delivery API | `delivery/test_api.py` |
| Transactions | `transactions/tests.py` |
| Bundle chain | `products/test_bundle_chain.py` (22 tests) |
| Smoke (all URLs) | `lakrish_mart/test_smoke.py` |

## Checklist for every new feature

1. Happy path — action succeeds, DB state is correct.
2. Role gate — wrong role gets 302/403, never the page.
3. Domain invariant — price ≥ floor, stock only via delivery, valid state transition.
4. Soft-delete visibility — hidden from default manager, visible via `all_objects`.

## Counting queries in a test (no debug toolbar)

```python
from django.test.utils import CaptureQueriesContext
from django.db import connection
with CaptureQueriesContext(connection) as ctx:
    response = self.client.get('/some/url/')
print(len(ctx.captured_queries))
```

## Health checks before pushing

```bash
python3 manage.py check
python3 manage.py makemigrations --check
```

# 14 — Stock Flow Test Scenarios

Use this article to repeat the tests on another system. Last run: 2026-11-20.
All scenarios pass.

## Test files

```bash
python3 manage.py test orders.test_stock_flow_e2e stockist.test_blocking_and_returns stockist.test_loose_blocking orders.test_nearest_first
```

## Scenarios

| # | Scenario | Expected result | Test method |
|---|----------|----------------|-------------|
| S1 | Customer orders 3; stockist 10, Distributor 0 | Filled from stockist | `test_stockist_stock_is_used_before_supplier` |
| S2 | Customer orders 3; Distributor 5, stockist 10 | Filled from Distributor | `test_distributor_stock_is_used_before_stockist` |
| S3 | Distributor 5 (4 blocked); stockist 10; order 3 | Distributor free=1, so fills from stockist | `test_blocked_distributor_packs_are_skipped` |
| S4 | Stockist 2; order 3 | No upper tier covers line; supplier path | `test_supplier_is_used_when_no_upper_tier_covers_the_line` |
| S5 | Customer removes item from pending order | Packs return to stockist | `test_customer_removing_the_item_returns_packs_to_the_stockist` |
| S6 | Customer orders 3 from supplier, reduces to 1 | 2 packs return to supplier | `test_reducing_a_supplier_item_returns_only_the_difference` |
| S7 | Customer tries to raise quantity | Refused, stock untouched | `test_increase_is_refused_and_stock_is_untouched` |
| S8 | Shop requests 4 from Distributor (stock 10) | Distributor blocks 4 | `test_shop_request_blocks_distributor_packs_at_once` |
| S9 | Distributor fills shop request | Shop +4; Distributor −4; block released | `test_distributor_fills_shop_request_from_its_stock` |
| S10 | Distributor has none, forwards to stockist | Stockist blocks 4; shop keeps waiting | `test_distributor_forwards_shop_request_to_stockist` |
| S11 | Second shop request when free packs short | Refused; first block unchanged | `test_second_shop_request_is_not_blocked_when_free_packs_are_short` |
| S12 | Stockist request rejected | Block released | `test_rejecting_a_request_releases_the_block` |
| S13 | Stockist request shipped | Stock down, block released, stockist +qty | `test_shipping_a_request_lowers_stock_and_releases_the_block` |
| S14 | Stockist delivers more than it holds | Refused | `test_delivery_refused_when_stockist_lacks_the_packs` |
| S15 | Loose request, stockist grams short | Refused | `test_block_then_refuse_when_free_grams_are_short` |
| S16 | Loose shop request | Distributor grams blocked; released on cancel | `test_shop_loose_request_blocks_distributor_grams` |
| S17 | No-buffer ON | Restock form hidden, server refuses restock | `test_restock_form_is_hidden_when_no_buffer_is_on` |
| S18 | Nothing free upstream | Product hidden from customer page | `test_product_with_no_stock_anywhere_is_hidden` |

## Open doubts

1. **Hold + request + confirm not built.** Nearest-first currently takes packs
   directly. See `kb/13` section 4.
2. **Who sees a customer order.** Stockist list still routes by order-level source.
   Not covered by a test.
3. **Customer orders do not block upper-tier stock** — they take it. Owner's rule
   says block.
4. **Supplier and stockist stock may overlap.** Confirm which count is authoritative
   when stockist holds packs that also appear at the supplier.
5. **Quantity increase** refused. Owner confirmed this is final.

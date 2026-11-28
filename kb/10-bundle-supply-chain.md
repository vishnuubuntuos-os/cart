# 10 — Bundle Supply Chain

Implemented 2026-11-17 for restock between businesses. Customers always buy
singles — bundle rules never apply at customer checkout.

## Bundle is a count

A bundle is not a separate stock type. It is a bundle size matched against the
loose count. A tier holding 30 units with bundle size 10 holds 3 bundles.
Bundle and loose are the same stock counted as one number.

## Rules

1. **Stockist may break a bundle.** Even when the supplier is bundle-only, a
   stockist can sell singles to a Distributor.
2. **Forward-only mode.** A stockist/Distributor can keep no loose stock and
   pass the upstream setting through unchanged.
3. **Settings levels.** Each tier has: global → supplier-level → product-level.
   Most specific wins. Modes: **Singles allowed**, **Bundle only**, **Follow upstream**.
4. **Each tier sets its own flag.** Stockist and Distributor pages are
   independent. Settings are not inherited by default.
5. **No buffer switch covers both pack and loose.** One `Wholesaler.no_buffer_stock`
   switch drives both paths via `products/bundle_chain.py::routes_via_wholesaler()`.

## Shop restock routing

| Distributor setting | Request goes to | Bundle rule applied to shop |
|---|---|---|
| Buffer ON (default) | Waits at Distributor (`awaiting_stock`) | Distributor's rule |
| Buffer OFF | Straight to Stockist (`pending`) | Stockist's rule |

At the Distributor, waiting pack requests have two actions:
- **Fill from my stock** — moves units; refused if Distributor is short.
- **Request from stockist** — quantity rounded up to stockist's bundle step;
  extra units stay at the Distributor.

## Code locations

| File | Role |
|------|------|
| `products/bundle_chain.py` | Chain registry: `effective_seller()`, `rule_mode()`, `required_multiple()`, `routes_via_wholesaler()` |
| `products/models.py` | `TierBundleRule`, `ProductBundle`, `ProductVariant.only_bundle` |
| `distributors/wholesaler_models.py` | `Wholesaler.no_buffer_stock` |
| `distributors/views.py` | Shop restock step and routing |
| `distributors/wholesaler_views.py` | `_handle_marketplace_packed`, `bundle_settings`, buffer switch |
| `stockist/views.py` | `bundle_settings` |
| `stockist/auto_restock.py` | Same step and routing for auto-requests |
| Tests | `products/test_bundle_chain.py` (22 tests) |

## Demo data

Script: `scripts/bundle_demo_setup.py` — safe to re-run, resets demo stock.

| SKU | Product | Bundle | Tier with bundle-only rule |
|-----|---------|--------|--------------------------|
| GREE-STXX-001 | Demo Bulk Rice 1 kg | 10 | Supplier |
| GREE-STXX-002 | Demo Bulk Sugar 1 kg | 25 | Stockist |
| GREE-STXX-003 | Demo Bulk Oil 1 L | 12 | Distributor |

## Open points

- Nearest-first checkout for bundle lines: owner to confirm if bundle lines
  need anything beyond the whole-line rule.
- Hold, request, confirm flow not built (see `13-stock-availability-and-blocking.md`
  section 9).

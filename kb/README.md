# Knowledge Base (KB) — Lakrish Mart / "Shop" Cart platform

Structured reference articles. For engineering history and owner decisions, see
`../PROJECT_NOTES.md`. For the AI-tools quick-start, see `00-ai-context.md`.

## Article index

| File | Contents |
|------|---------|
| [00 — AI Context](00-ai-context.md) | **Read first if you are an AI tool.** Naming map, core rules, price pipeline, conventions. Do not edit. |
| [01 — Project Overview](01-project-overview.md) | Product description, tech stack, how to run, key root files. |
| [02 — Domain Model & Roles](02-domain-model-and-roles.md) | Supply chain, 6 roles, naming map, joining rules. |
| [03 — Apps & Architecture](03-apps-and-architecture.md) | Django apps, URL map, data policies, SKU format. |
| [04 — Pricing & Stock Flow](04-pricing-and-stock-flow.md) | Index → 04a and 04b |
| [04a — Price Pipeline](04a-pricing-pipeline.md) | Floor, MRP cap, suggested price, direct supply, stale prices. |
| [04b — Stock Flow](04b-stock-flow.md) | Stock counts, blocking, nearest-first checkout, auto-restock, FIFO. |
| [05 — Features Catalogue](05-features.md) | Own-products, rentals, reward points, direct supply, bundle chain, admin. |
| [06 — Testing & Operations](06-testing-and-ops.md) | Index → 06a and 06b |
| [06a — Testing](06-testing.md) | Running tests, `build_world()`, test file locations, debugging. |
| [06b — Operations](06-operations.md) | Health checks, backups, seeding, management commands, logs, common mistakes. |
| [07 — Supplier Shipment Routing](07-supplier-shipment-routing.md) | `delivery_target`, `shipment_mode`, skip-tier rule, `SupplierShipment` record. |
| [08 — Supplier Suspension](08-supplier-suspension.md) | Login block, in-progress order guard, buffer-stock visibility cascade. |
| [09 — Account Lifecycle](09-account-lifecycle.md) | Active → Suspended → Deleted → Purged; grace period; purge job. |
| [10 — Bundle Supply Chain](10-bundle-supply-chain.md) | Bundle-is-a-count rule, tier settings, no-buffer switch, routing. |
| [11 — Requirements & Decision Log](11-requirements-decision-log.md) | Condensed key decisions table; full history in `PROJECT_NOTES.md`. |
| [12 — Handover: Owner Context](12-handover-owner-context.md) | **Read first in a new session.** Current state, open items, mistakes to avoid. |
| [13 — Stock Availability & Blocking](13-stock-availability-and-blocking.md) | Owner-approved rules, status by rule, known gaps, applied migrations. |
| [14 — Stock Flow Tests](14-stock-flow-tests-and-doubts.md) | Scenario table, test methods, open doubts. |
| [15 — Git & Linux Workflow](15-git-and-linux-workflow.md) | Push, health checks, model changes, undoing mistakes. |
| [16 — Activity Logger](16-activity-logger.md) | `act` singleton API, log format, usage patterns. |
| [17 — Service Layer](17-service-layer.md) | `distributors/services.py`, `shop_blocking.py`, `upstream_stock.py`, `stock_return.py`, `supply_requests.py`. |
| [18 — Payments & Commission](18-payments-and-commission.md) | `CommissionRule`, `resolve_commission`, `RoleSettlement`, procurement models. |
| [19 — Rewards & Wallet](19-rewards-and-wallet.md) | `RewardPoints` vs `Wallet`, `RewardConfig`, helpers. |
| [20 — Management Commands](20-management-commands.md) | All management commands, purposes, notes. |

## Where else project knowledge lives

| Source | What it is |
|--------|-----------|
| `kb/` (this folder) | Organised reference — the stable "how it works" view. |
| `../PROJECT_NOTES.md` | Chronological decisions / changelog. Source of truth for *why* and *when*. |
| `../DOMAIN_MODEL.md` | Foundational rule: the platform is distributor-based. |
| `../README.md` | Local setup & run instructions. |
| `../_backup/` | Local-only archive of retired files (gitignored). |

Rule of thumb: **PROJECT_NOTES.md** = the diary. **kb/** = the handbook.

_Last reviewed: 2026-11-20 (audit pass: split large files, added 16–20, fixed accuracy)._

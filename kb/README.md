# Knowledge Base — Lakrish Mart

Structured reference for the project. Start here. Each article is under 80 lines.

## Where knowledge lives

| Source | Purpose | Update? |
|---|---|---|
| `kb/` (here) | How it works — current, accurate, concise | Yes — update when code changes |
| `../PROJECT_NOTES.md` | Why/when decisions were made — append-only history | Append only |
| `../DOMAIN_MODEL.md` | The one foundational rule (distributor-based platform) | Rarely |
| `../README.md` | Setup and run instructions | When setup changes |
| `../_backup/` | Retired files — gitignored, never pushed | No |

## Articles

### Core — read these first
| # | File | Covers |
|---|---|---|
| 00 | [00-ai-context.md](00-ai-context.md) | **For AI tools** — naming map, all core rules, conventions in one place |
| 01 | [01-project-overview.md](01-project-overview.md) | Stack, run instructions, key files, Indian number formatting |
| 02 | [02-domain-model-and-roles.md](02-domain-model-and-roles.md) | Supply chain, 6 roles, naming map, login, `build_world()` |
| 03 | [03-apps-and-architecture.md](03-apps-and-architecture.md) | All Django apps, URL map, middleware, context processors, data policies |

### Pricing & Stock
| # | File | Covers |
|---|---|---|
| 04a | [04a-pricing-pipeline.md](04a-pricing-pipeline.md) | Price chain, `get_stockist_price`, MRP/suggested/floor/direct-supply rules, stale prices |
| 04b | [04b-stock-flow.md](04b-stock-flow.md) | Where stock lives per tier, stock rules, nearest-first checkout, blocking helpers |

### Features & Domain Rules
| # | File | Covers |
|---|---|---|
| 05 | [05-features.md](05-features.md) | Own-products, supplier model, rentals, rewards, delivery zones, support tickets, transactions audit, removed features |
| 07 | [07-supplier-shipment-routing.md](07-supplier-shipment-routing.md) | `delivery_target`, collect/send modes, skip-tier rules, shipment statuses |
| 08 | [08-supplier-suspension.md](08-supplier-suspension.md) | Suspension login block, in-progress order guard, buffer-stock visibility cascade |
| 09 | [09-account-lifecycle.md](09-account-lifecycle.md) | Active → Suspended → Deleted → Purged flow, grace period, purge job |
| 10 | [10-bundle-supply-chain.md](10-bundle-supply-chain.md) | Bundle rules per tier, no-buffer switch, routing, `bundle_chain.py` |
| 13 | [13-stock-availability-and-blocking.md](13-stock-availability-and-blocking.md) | Free stock, blocking rules, nearest-first status, known gaps, open decisions |

### Code Reference
| # | File | Covers |
|---|---|---|
| 16 | [16-activity-logger.md](16-activity-logger.md) | `act` singleton — all methods, format, usage |
| 17 | [17-service-layer.md](17-service-layer.md) | `services.py`, `shop_blocking.py`, `upstream_stock.py`, `stock_return.py`, `bundle_chain.py` |
| 18 | [18-payments-and-commission.md](18-payments-and-commission.md) | COD payment, `CommissionRule`, `RoleSettlement`, procurement |
| 19 | [19-rewards-and-wallet.md](19-rewards-and-wallet.md) | RewardPoints vs Wallet — the difference, `RewardConfig`, helper functions |
| 20 | [20-management-commands.md](20-management-commands.md) | All management commands, cron setup |
| 21 | [21-cart-and-checkout.md](21-cart-and-checkout.md) | DB cart, guest cart, floor in cart, checkout flow, partial shipment, order edits |
| 22 | [22-accounts-and-auth.md](22-accounts-and-auth.md) | Login identifiers, decorators, password reset, `CustomerAddress`, soft-delete |
| 23 | [23-known-structure-notes.md](23-known-structure-notes.md) | Known structural notes — transactions overlap, large views files, duplicate file names, what not to touch |

### Testing & Operations
| # | File | Covers |
|---|---|---|
| 06t | [06-testing.md](06-testing.md) | Running tests, `build_world()` factory, test file map, checklist, query counting |
| 06o | [06-operations.md](06-operations.md) | Backups, seed scripts, dev credentials, log files, `SiteSettings`, Render deploy |
| 14 | [14-stock-flow-tests-and-doubts.md](14-stock-flow-tests-and-doubts.md) | S1–S19 scenario table, test file names, open doubts |
| 15 | [15-git-and-linux-workflow.md](15-git-and-linux-workflow.md) | Push commands, undo, run server, health checks, remote details |

### Decision History
| # | File | Covers |
|---|---|---|
| 11 | [11-requirements-decision-log.md](11-requirements-decision-log.md) | Owner decisions table — what was decided and where it lives in code |
| 12 | [12-handover-owner-context.md](12-handover-owner-context.md) | **Read first in a new session** — current state, open items, mistakes to avoid |

---

## `_backup/` — Retired files (gitignored)

| Path | Contents |
|---|---|
| `_backup/dir_screenshots/` | Screenshots from Windows dev session |
| `_backup/qodo_config/` | Qodo AI tool config (old machine) |
| `_backup/old_logs/` | Audit reports and SKU reissue CSVs from Oct–Nov 2026 |
| `_backup/diagnostic_scripts/` | `check_transactions.py`, `check_dupes.py`, `compile_messages.py` |
| `_backup/old_html_docs/` | `endpoint_galaxy.html`, `how_it_works.html`, `project_checklist.html`, `supplier_options_checklist.html` — moved from root Nov 2026. **Delete after 2027-01-01** if not needed. |
| `_backup/stock_sheet_preview.xlsx` | Sample Excel stock sheet output |

Permanently deleted (not recoverable): 14 `db.sqlite3.bak-*` files (~134 MB),
`.venv-win/`, `runvenv/`, `winvenv/` (Windows environments, ~227 MB), `push.ps1`, `server.err`.

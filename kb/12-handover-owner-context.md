# 12 — Handover: Owner Context and Open Items

Read this first in any new session. Last updated: 2026-11-20.

## 1. How the owner works

- Ask before any destructive action (deletes, migrations, password changes).
  State the target database first. Take a backup first.
- `db.sqlite3` is the dev/live DB (labelled PROD by default). `db_demo.sqlite3`
  is used with `LAKRISH_DB_MODE=demo`. Confirm before any delete.
- Log every owner request and answer in `kb/11` and `PROJECT_NOTES.md`.
- Keep the knowledge base current in the same turn as the code change.
- Short answers with the exact screen, URL, or count help most.

## 2. Domain rules

Supply chain: **Supplier → Stockist → Distributor (code `wholesaler`) →
Marketplace (code `distributor`) → Customer**. See `kb/02`.

- A shop's own login has role `distributor`. Count customers with `role='customer'`.
- Customers always buy singles. Bundle rules apply only between businesses.
- Stock rises only through delivered restock requests.
- Customer price never goes below the chain cost (floor).
- A supplier's product shows in shops only after the stockist confirms charges
  (`charges_confirmed`).

## 3. Environment

- Dev server: `DEBUG=True python3 manage.py runserver 127.0.0.1:8888`.
- Database: `db.sqlite3` (git-ignored). Backups: `db.sqlite3.bak-before-*`.
- Test suite: 196 tests at last run.
- Owner's key logins (dev DB): supplier `9100000010`, stockist `9000000004`,
  Distributor `9710000004`, shop `9100000020`, customer `9100000033`,
  admin `9000000005`.

## 4. Current state (2026-11-20)

- Blocking, nearest-first checkout, distributor-to-shop blocking, loose blocking,
  and automatic shop-request blocking: all built and tested.
- Activity logs for all roles on order actions: added.
- Migrations applied to `db.sqlite3` (backups kept).
- **CORRECTION**: nearest-first currently takes packs directly. Owner's rule is
  block + request + confirm. Not yet built. See `kb/13` section 8.

## 5. Open items

1. **Hold, request, confirm flow** — not built. Each tier must confirm before
   packs move. Auto switch (OFF by default). See `kb/13` section 9.
2. **Who sees a customer order** — Stockist order list uses order-level source,
   so orders filled by Distributor still appear to the Stockist. Bug.
3. **Full checkout test** — owner to place orders from each role.
4. **Stock unit when loose is off** (product 111): allow editing the unit?
5. **Millilitres**: apply the 50 ml rule to Litres, same as the 50 g rule for grams?
6. **Nine pre-existing test failures** in `products` and `stockist` (see `kb/14`).
7. **Commit and push**: needs owner's go-ahead. Pushing may trigger a Render deploy.

## 6. Mistakes to avoid

- Running migrations without a fresh backup.
- Assuming a supplier status of `active` — it is `approved` or `suspended` only.
- Storing kilograms as `kg` in the form while filters expect grams (use the 50 g rule).
- Two scripts on one page fighting over `#selectAll` — use `window._bulkScriptOwner = true`.
- Nested forms — use the HTML `form` attribute instead.
- Fabricated output — verify each claim with a command or a test.
- Storing passwords in notes or the KB.

## 7. Where to look

| Need | File |
|------|------|
| Bundle rules | `kb/10` |
| Decision log | `kb/11` |
| Testing, backups, logs | `kb/06-testing.md`, `kb/06-operations.md` |
| Supply chain, naming | `kb/02` |
| Pricing, stock flow | `kb/04a`, `kb/04b` |
| Shipment routing | `kb/07` |
| Suspension, lifecycle | `kb/08`, `kb/09` |
| Stock blocking and returns | `kb/13` |
| Engineering history | `../PROJECT_NOTES.md` |

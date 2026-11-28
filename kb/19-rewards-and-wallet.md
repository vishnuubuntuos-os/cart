# 19 — Rewards & Wallet

## The critical difference

| | Reward Points | Rental Wallet |
|---|---|---|
| What | Points (1 pt = ₹1) | Real money (₹) |
| Loaded by | Auto on delivery + manual by shop | Customer paying shop cash |
| Spent on | Order discounts at checkout | Renting equipment |
| App | `distributors/reward_models.py` + `rewards.py` | `rentals/models.py` + `services.py` |
| Model | `RewardPoints` | `Wallet` |
| **Mix?** | **Never** | **Never** |

Both are per (customer, shop) — a customer's points/wallet in shop A are
invisible in shop B.

## Reward points (`distributors/`)

**Config per shop** (`RewardConfig`):
- `is_enabled` — master on/off
- `points_earn_percent` — % of distributor margin auto-given on delivery
- `min_points_to_redeem` — minimum balance before checkout redemption
- `max_redeem_percent` — max % of order payable with points
- `welcome_bonus_enabled` / `welcome_bonus_points`

**Balance** (`RewardPoints`): `balance`, `total_earned`, `total_redeemed`.

**Transactions** (`RewardTransaction`): `allocated`, `redeemed`, `adjusted`.

**Key functions** (`distributors/rewards.py`):
```python
earn_points(order)                          # auto-called on delivery
allocate_points(distributor, customer, points, order, note)  # manual grant
redeem_points(customer, distributor, points, order)          # at checkout → ₹ discount
get_balance(customer, distributor)          # returns RewardPoints (creates if missing)
```

## Rental wallet (`rentals/`)

**Key functions** (`rentals/services.py`):
```python
wallet_balance(customer, distributor)       # → Decimal
credit_wallet(customer, distributor, amount, kind, note, by, booking)
debit_wallet(customer, distributor, amount, kind, note, by, booking)
# Both use select_for_update(); debit raises ValueError if balance short
```

**Transaction kinds** (`WalletTransaction.kind`):
`load`, `rent_pay`, `shop_pay`, `rent_earn`, `refund`, `damage`, `adjust`

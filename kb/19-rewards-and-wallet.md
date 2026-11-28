# 19 — Rewards and Wallet

Two separate systems. They never mix.

## Reward Points

**Files:** `distributors/reward_models.py`, `distributors/rewards.py`

### Models

| Model | Purpose |
|-------|---------|
| `RewardConfig` | Per distributor (shop). Config for the points programme. |
| `RewardPoints` | Per (customer, distributor). Running balance. |
| `RewardTransaction` | Ledger entry for every change. |

**RewardConfig fields:**
- `is_enabled` — master on/off per shop
- `points_earn_percent` — % of distributor margin auto-granted on delivery
- `min_points_to_redeem` — minimum balance before redeem is allowed
- `max_redeem_percent` — maximum % of order value payable with points
- `welcome_bonus_enabled`, `welcome_bonus_points` — new customer bonus

**RewardPoints fields:** `balance`, `total_earned`, `total_redeemed`.

**RewardTransaction.transaction_type:** `allocated`, `redeemed`, `adjusted`.

1 point = ₹1. Per-shop isolation: a customer's points in shop A are invisible
in shop B.

### Helpers (`distributors/rewards.py`)

```python
from distributors.rewards import earn_points, allocate_points, redeem_points, get_balance

earn_points(order)                      # auto-called on delivery
allocate_points(distributor, customer, points, order=None, note='')
redeem_points(customer, distributor, points, order=None)  # returns ₹ discount
get_balance(customer, distributor)      # returns RewardPoints instance
```

## Rentals Wallet

**File:** `rentals/models.py`

Real money loaded by the customer paying the shop cash. Spent on rent.
**Never mix with reward points.**

### Models

| Model | Purpose |
|-------|---------|
| `Wallet` | Per (customer, distributor). `balance` in ₹. |
| `WalletTransaction` | Auditable ledger entry. |

**WalletTransaction.kind choices:**
- `load` — cash paid to shop, wallet credited
- `rent_pay` — customer pays rent from wallet
- `shop_pay` — shop order paid from wallet
- `rent_earn` — owner earns rent
- `refund` — refund on reject/cancel-before-start
- `damage` — damage/loss charge to renter
- `adjust` — manual adjustment

### Zero commission rule

- Customer-owned item → full rent goes to owner's wallet.
- Shop-owned item → no wallet transfer; shop redeems directly.
- Distributor-owned item → amount recorded, settled offline.

## Comparison

| Property | Reward Points | Wallet |
|---------|--------------|--------|
| Unit | Points (1 pt = ₹1) | Real money (₹) |
| Source | Auto on delivery + manual | Cash paid to shop |
| Use | Discount on orders | Rent payments |
| Isolation | Per (customer, shop) | Per (customer, shop) |
| Model | `RewardPoints` | `Wallet` |

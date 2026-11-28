# Renamed to stock_filter.py — this shim keeps old imports working.
from products.stock_filter import (  # noqa: F401
    KG_FROM_GRAMS,
    effective_stock_unit,
    annotate_min_active_pack,
    effective_unit_q,
)

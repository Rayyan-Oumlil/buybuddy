"""The lowest price found for a product on each day, so a price can be compared with the usual one.

Products are stored as a hash: what someone searched for cannot be read back from here.
"""

from statistics import median
from typing import Optional

from app.core.database import get_db
from app.core.secrets import hash_code
from app.models.schemas import SearchQuery

DAYS_NEEDED = 3  # fewer days would say more about luck than about the price


def _product(query: SearchQuery) -> str:
    return hash_code(f"{query.country}|{query.condition}|{query.text.lower().strip()}")


def usual(query: SearchQuery) -> Optional[float]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT lowest FROM prices WHERE product = ? AND day < date('now') AND day >= date('now', '-90 days')",
            (_product(query),),
        ).fetchall()
    return round(median(row["lowest"] for row in rows), 2) if len(rows) >= DAYS_NEEDED else None


def record(query: SearchQuery, lowest: float) -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO prices (product, day, lowest) VALUES (?, date('now'), ?)"
            " ON CONFLICT DO UPDATE SET lowest = MIN(lowest, excluded.lowest)",
            (_product(query), lowest),
        )

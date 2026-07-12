"""Longitudinal tracking: identity across snapshots, price cuts, re-listings."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .models import Listing


@dataclass
class PriceChange:
    fingerprint: str
    neighborhood: str
    old_price: Decimal
    new_price: Decimal

    @property
    def pct(self) -> float:
        return float((self.new_price - self.old_price) / self.old_price * 100)


@dataclass
class DiffResult:
    new_listings: list[Listing]
    price_cuts: list[PriceChange]
    price_rises: list[PriceChange]
    relisted: list[Listing]  # same fingerprint, new listing_id


def diff_snapshots(previous: list[Listing], current: list[Listing]) -> DiffResult:
    """Compare two harvests keyed by fingerprint (identity, not portal id)."""
    prev_by_fp = {l.fingerprint(): l for l in previous}
    prev_ids = {l.listing_id for l in previous}

    new_listings, cuts, rises, relisted = [], [], [], []
    for cur in current:
        fp = cur.fingerprint()
        prev = prev_by_fp.get(fp)
        if prev is None:
            new_listings.append(cur)
            continue
        if cur.listing_id != prev.listing_id and cur.listing_id not in prev_ids:
            relisted.append(cur)
        if cur.price < prev.price:
            cuts.append(PriceChange(fp, cur.neighborhood, prev.price, cur.price))
        elif cur.price > prev.price:
            rises.append(PriceChange(fp, cur.neighborhood, prev.price, cur.price))
    return DiffResult(new_listings, cuts, rises, relisted)

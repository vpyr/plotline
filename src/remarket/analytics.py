"""Market analytics: price-per-m² by neighborhood, deal detection."""
from __future__ import annotations

from decimal import Decimal
from statistics import median, pstdev

from .models import Listing


def median_price_per_m2(listings: list[Listing]) -> dict[str, Decimal]:
    buckets: dict[str, list[Decimal]] = {}
    for l in listings:
        buckets.setdefault(l.neighborhood, []).append(l.price_per_m2)
    return {n: Decimal(str(median(v))).quantize(Decimal("0.01"))
            for n, v in buckets.items()}


def neighborhood_stats(listings: list[Listing]) -> dict[str, dict]:
    buckets: dict[str, list[Listing]] = {}
    for l in listings:
        buckets.setdefault(l.neighborhood, []).append(l)
    out = {}
    for n, ls in buckets.items():
        ppm = [float(l.price_per_m2) for l in ls]
        out[n] = {
            "count": len(ls),
            "median_price_per_m2": float(median(ppm)),
            "min_price_per_m2": min(ppm),
            "max_price_per_m2": max(ppm),
        }
    return out


def find_deals(listings: list[Listing], sigmas: float = 1.0) -> list[Listing]:
    """Listings priced more than `sigmas` std-devs below their neighborhood's
    mean price/m²."""
    by_hood: dict[str, list[Listing]] = {}
    for l in listings:
        by_hood.setdefault(l.neighborhood, []).append(l)

    deals = []
    for ls in by_hood.values():
        if len(ls) < 3:
            continue
        ppm = [float(l.price_per_m2) for l in ls]
        mean = sum(ppm) / len(ppm)
        sd = pstdev(ppm)
        if sd == 0:
            continue
        for l in ls:
            if float(l.price_per_m2) < mean - sigmas * sd:
                deals.append(l)
    return deals

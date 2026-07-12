"""Reject unusable records and retain a reason for each rejection."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .models import Listing, RawListing

# Sane bounds for a mid-size market. Tune per portal/city.
MIN_AREA = Decimal("8")
MAX_AREA = Decimal("2000")
MIN_PRICE = Decimal("1000")
MAX_PRICE_PER_M2 = Decimal("100000")


@dataclass
class GateResult:
    accepted: list[Listing] = field(default_factory=list)
    quarantined: list[tuple[RawListing, str]] = field(default_factory=list)


def validate_one(raw: RawListing) -> Listing:
    """Raise ValueError with a human reason if the record is unusable."""
    if raw.price is None or raw.price < MIN_PRICE:
        raise ValueError(f"price missing or below {MIN_PRICE}")
    if raw.area_m2 is None:
        raise ValueError("area missing")
    if not (MIN_AREA <= raw.area_m2 <= MAX_AREA):
        raise ValueError(f"area {raw.area_m2} outside [{MIN_AREA}, {MAX_AREA}]")
    if not raw.neighborhood.strip():
        raise ValueError("neighborhood missing")

    listing = Listing(
        listing_id=raw.listing_id, title=raw.title or "(untitled)",
        price=raw.price, area_m2=raw.area_m2, rooms=raw.rooms,
        neighborhood=raw.neighborhood.strip(), address=raw.address, url=raw.url,
    )
    if listing.price_per_m2 > MAX_PRICE_PER_M2:
        raise ValueError(f"price/m² {listing.price_per_m2} implausibly high "
                         f"(likely a parsing error)")
    return listing


def run_gate(raws: list[RawListing]) -> GateResult:
    result = GateResult()
    for raw in raws:
        try:
            result.accepted.append(validate_one(raw))
        except ValueError as exc:
            result.quarantined.append((raw, str(exc)))
    return result

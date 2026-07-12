"""Domain models. Personal data is deliberately excluded (LGPD/GDPR)."""
from __future__ import annotations

import hashlib
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class RawListing(BaseModel):
    """Straight from the harvester, before the quality gate."""

    listing_id: str
    title: str = ""
    price: Decimal | None = None
    area_m2: Decimal | None = None
    rooms: int | None = None
    neighborhood: str = ""
    address: str = ""
    url: str = ""


class Listing(BaseModel):
    """A validated, analysis-ready listing."""

    listing_id: str
    title: str
    price: Decimal
    area_m2: Decimal
    rooms: int | None
    neighborhood: str
    address: str = ""
    url: str = ""
    lat: float | None = None
    lon: float | None = None
    seen_on: date = Field(default_factory=date.today)

    @property
    def price_per_m2(self) -> Decimal:
        return (self.price / self.area_m2).quantize(Decimal("0.01"))

    def fingerprint(self) -> str:
        """Stable identity across snapshots even if the portal reissues IDs."""
        raw = f"{self.neighborhood}|{self.address}|{self.area_m2}|{self.rooms}"
        return hashlib.sha256(raw.lower().encode()).hexdigest()[:16]

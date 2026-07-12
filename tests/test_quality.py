from decimal import Decimal

import pytest

from remarket.harvest import load_json
from remarket.models import RawListing
from remarket.quality import run_gate, validate_one
from pathlib import Path

EX = Path(__file__).parent.parent / "examples"


def test_valid_listing_passes():
    raw = RawListing(listing_id="1", price=Decimal("450000"),
                     area_m2=Decimal("75"), rooms=2, neighborhood="Centro")
    listing = validate_one(raw)
    assert listing.price_per_m2 == Decimal("6000.00")


@pytest.mark.parametrize("kw,reason_contains", [
    (dict(price=Decimal("0")), "price"),
    (dict(area_m2=Decimal("5")), "area"),
    (dict(area_m2=None), "area missing"),
    (dict(neighborhood=""), "neighborhood"),
])
def test_invalid_listings_are_rejected(kw, reason_contains):
    base = dict(listing_id="1", price=Decimal("450000"),
                area_m2=Decimal("75"), rooms=2, neighborhood="Centro")
    base.update(kw)
    with pytest.raises(ValueError) as exc:
        validate_one(RawListing(**base))
    assert reason_contains in str(exc.value)


def test_gate_quarantines_with_reasons():
    gate = run_gate(load_json(EX / "snapshot_week1.json"))
    assert len(gate.accepted) == 5
    assert len(gate.quarantined) == 3
    reasons = " ".join(r for _, r in gate.quarantined)
    assert "price" in reasons and "area" in reasons and "neighborhood" in reasons

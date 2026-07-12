from decimal import Decimal
from pathlib import Path

from remarket.analytics import find_deals, median_price_per_m2, neighborhood_stats
from remarket.harvest import load_json
from remarket.models import Listing
from remarket.quality import run_gate
from remarket.snapshots import diff_snapshots

EX = Path(__file__).parent.parent / "examples"


def _week(name):
    return run_gate(load_json(EX / name)).accepted


def test_median_price_per_m2():
    listings = _week("snapshot_week1.json")
    med = median_price_per_m2(listings)
    assert "Centro" in med and "Jardins" in med
    assert med["Jardins"] == Decimal("10000.00")  # 1.2M / 120


def test_find_deals_flags_cheap_fixer():
    listings = _week("snapshot_week1.json")
    deals = find_deals(listings, sigmas=1.0)
    # L4 (300k/80 = 3750 R$/m²) is well below Centro's others.
    assert any(d.listing_id == "L4" for d in deals)


def test_diff_detects_cut_new_and_relist():
    prev = _week("snapshot_week1.json")
    cur = _week("snapshot_week2.json")
    d = diff_snapshots(prev, cur)
    # L1 dropped 450k -> 430k
    assert any(round(c.pct) == -4 for c in d.price_cuts)
    # L6 is brand new
    assert any(l.listing_id == "L6" for l in d.new_listings)
    # L3 came back under a new id (L3-NEW) with same fingerprint
    assert any(l.listing_id == "L3-NEW" for l in d.relisted)


def test_fingerprint_stable_across_id_change():
    a = Listing(listing_id="X", title="t", price=Decimal("1"), area_m2=Decimal("40"),
                rooms=1, neighborhood="Centro", address="Rua C 300")
    b = Listing(listing_id="Y", title="t2", price=Decimal("2"), area_m2=Decimal("40"),
                rooms=1, neighborhood="Centro", address="Rua C 300")
    assert a.fingerprint() == b.fingerprint()

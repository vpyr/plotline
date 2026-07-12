# Plotline

Plotline analyzes property listings across multiple snapshots. It rejects malformed records with specific reasons, detects price changes and relistings, and calculates neighborhood price-per-square-meter statistics.

Two sample snapshots are included for an offline demonstration.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .

remarket analyze examples/snapshot_week1.json
remarket diff examples/snapshot_week1.json examples/snapshot_week2.json
```

`analyze` separates accepted and quarantined records before calculating neighborhood statistics:

```text
5 accepted, 3 quarantined
quarantined BAD1: price missing or below 1000
quarantined BAD2: area 5 outside [8, 2000]
quarantined BAD3: neighborhood missing
```

`diff` compares the two snapshots:

```text
1 new, 2 price cuts, 1 re-listed
cut: Centro 450000 -> 430000 (-4.4%)
relisted: L3-NEW (Centro)
```

## Listing identity

Portals sometimes assign a new ID when an existing property is posted again. Plotline also fingerprints neighborhood, address, area, and room count. If that fingerprint remains stable under a new portal ID, the diff reports a relisting instead of a new property.

## Quality and analytics

The quality gate checks price, area, neighborhood, and plausible price per square meter. Rejected listings keep their reason so data problems can be reviewed instead of disappearing silently.

Accepted records feed median price-per-square-meter summaries by neighborhood. The deal finder identifies listings more than one standard deviation below their neighborhood mean.

## Optional Playwright harvester

```bash
pip install -e '.[harvest]'
playwright install chromium
```

`harvest_portal` accepts selectors for cards and fields, then scrolls a result page with a delay between loads. Portal markup and access rules vary, so callers must supply selectors and confirm that automated access is permitted.

## Tests

```bash
pytest -q
```

The 17 tests cover numeric parsing, quarantine reasons, fingerprints, snapshot differences, neighborhood summaries, and deal detection.

## Responsible use

Collect only public property data. Do not bypass authentication or CAPTCHAs, and do not store agent or owner contact details. Use low request rates and follow each portal's published rules.

"""Playwright harvester for JS-heavy portals. Imported lazily so the tested
analytics core needs no browser. Also provides a JSON loader for demos.

The harvester accepts CSS selectors for result cards and their fields. Callers
must adapt those selectors to the target portal and follow its access rules.
"""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from .models import RawListing


def load_json(path: str | Path) -> list[RawListing]:
    """Load raw listings from a JSON array (demo / offline testing)."""
    data = json.loads(Path(path).read_text())
    out = []
    for item in data:
        out.append(RawListing(
            listing_id=str(item["id"]),
            title=item.get("title", ""),
            price=_dec(item.get("price")),
            area_m2=_dec(item.get("area_m2")),
            rooms=item.get("rooms"),
            neighborhood=item.get("neighborhood", ""),
            address=item.get("address", ""),
            url=item.get("url", ""),
        ))
    return out


def _dec(v) -> Decimal | None:
    return None if v is None else Decimal(str(v))


async def harvest_portal(search_url: str, card_sel: str, field_sels: dict[str, str],
                         max_pages: int = 5, throttle_s: float = 2.0) -> list[RawListing]:
    """Drive a real browser through infinite-scroll/paginated results.

    Requires `pip install .[harvest]` and `playwright install chromium`.
    """
    from playwright.async_api import async_playwright  # lazy
    import asyncio

    listings: list[RawListing] = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="RemarketBot/0.1 (+https://example.com/bot; research)")
        page = await context.new_page()
        await page.goto(search_url, wait_until="networkidle")

        seen = 0
        for _ in range(max_pages):
            cards = await page.query_selector_all(card_sel)
            for card in cards[seen:]:
                fields = {}
                for name, sel in field_sels.items():
                    el = await card.query_selector(sel)
                    fields[name] = (await el.inner_text()).strip() if el else None
                listings.append(_from_fields(fields))
            seen = len(cards)
            # scroll to trigger the next batch; polite pause between loads
            await page.mouse.wheel(0, 20000)
            await asyncio.sleep(throttle_s)
            await page.wait_for_load_state("networkidle")

        await browser.close()
    return listings


def _from_fields(fields: dict) -> RawListing:
    from .normalize import parse_number  # local import keeps module lightweight
    return RawListing(
        listing_id=fields.get("id") or "",
        title=fields.get("title") or "",
        price=parse_number(fields.get("price")),
        area_m2=parse_number(fields.get("area")),
        rooms=int(parse_number(fields.get("rooms")) or 0) or None,
        neighborhood=fields.get("neighborhood") or "",
        address=fields.get("address") or "",
        url=fields.get("url") or "",
    )

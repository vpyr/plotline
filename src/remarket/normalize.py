"""Numeric parsing helpers shared by the harvester."""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation


def parse_number(text: str | None) -> Decimal | None:
    """Extract a Decimal from noisy text like 'R$ 450.000' or '85 m²'."""
    if not text:
        return None
    cleaned = re.sub(r"[^\d.,]", "", text)
    if not cleaned:
        return None
    if "," in cleaned and "." in cleaned:
        # The rightmost separator is the decimal separator.
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        # Multiple commas => thousands; a single ",dd" tail => decimal.
        if cleaned.count(",") > 1:
            cleaned = cleaned.replace(",", "")
        elif re.search(r",\d{1,2}$", cleaned):
            cleaned = cleaned.replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "." in cleaned:
        # Multiple dots => thousands; a single ".ddd" group => thousands too.
        if cleaned.count(".") > 1 or re.fullmatch(r"\d{1,3}\.\d{3}", cleaned):
            cleaned = cleaned.replace(".", "")
        # otherwise a single dot with non-3-digit tail is a real decimal point
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None

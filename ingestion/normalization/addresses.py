from __future__ import annotations

import re
import unicodedata

REPLACEMENTS = (
    (r"\btp\.?\s*hcm\b", "thành phố hồ chí minh"),
    (r"\bho chi minh city\b", "thành phố hồ chí minh"),
    (r"\bhcmc\b", "thành phố hồ chí minh"),
    (r"\bq\.?\s*(\d+)\b", r"quận \1"),
    (r"\bp\.?\s*(\d+)\b", r"phường \1"),
)


def normalize_address(value: str | None) -> str:
    text = unicodedata.normalize("NFC", value or "").casefold().strip()
    for pattern, replacement in REPLACEMENTS:
        text = re.sub(pattern, replacement, text)
    text = re.sub(r"\s*,\s*", ", ", text)
    return re.sub(r"\s+", " ", text).strip(" ,")

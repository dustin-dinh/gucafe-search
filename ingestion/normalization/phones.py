from __future__ import annotations

import re


def normalize_phone(value: str | None) -> str:
    if not value:
        return ""
    first = re.split(r"[;/|]", value, maxsplit=1)[0].strip()
    digits = re.sub(r"\D", "", first).removeprefix("00")
    if digits.startswith("84") and 10 <= len(digits) <= 12:
        return f"+{digits}"
    if digits.startswith("0") and 9 <= len(digits) <= 11:
        return f"+84{digits[1:]}"
    if first.startswith("+") and 8 <= len(digits) <= 15:
        return f"+{digits}"
    return ""

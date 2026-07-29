from __future__ import annotations

import re
import unicodedata

GENERIC_WORDS = {"cafe", "coffee", "ca", "phe", "quan", "shop"}


def without_accents(value: str) -> str:
    value = value.replace("đ", "d").replace("Đ", "D")
    return "".join(
        char
        for char in unicodedata.normalize("NFD", value)
        if unicodedata.category(char) != "Mn"
    )


def normalize_name(value: str | None) -> tuple[str, str, str]:
    display = unicodedata.normalize("NFC", value or "").strip()
    display = re.sub(r"\s+", " ", display)
    matching = without_accents(display).casefold()
    matching = re.sub(r"[^\w\s-]", " ", matching, flags=re.UNICODE)
    normalized = re.sub(r"\s+", " ", matching).strip()
    reduced = " ".join(
        token for token in normalized.split() if token not in GENERIC_WORDS
    )
    return display, normalized, reduced or normalized

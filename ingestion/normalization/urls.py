from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TRACKING_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid"}


def normalize_url(value: str | None) -> str:
    if not value:
        return ""
    raw = value.strip()
    if not raw:
        return ""
    if "://" not in raw:
        raw = f"https://{raw}"
    try:
        parts = urlsplit(raw)
    except ValueError:
        return ""
    if not parts.hostname:
        return ""
    host = parts.hostname.casefold()
    if parts.port:
        host = f"{host}:{parts.port}"
    query = urlencode(
        [
            (key, item)
            for key, item in parse_qsl(parts.query, keep_blank_values=True)
            if not key.casefold().startswith("utm_")
            and key.casefold() not in TRACKING_KEYS
        ]
    )
    path = parts.path.rstrip("/") or ""
    return urlunsplit((parts.scheme.casefold(), host, path, query, ""))


def split_social_urls(values: list[str]) -> tuple[str, str, str]:
    website = facebook = instagram = ""
    for value in values:
        normalized = normalize_url(value)
        host = urlsplit(normalized).hostname or ""
        if "facebook.com" in host and not facebook:
            facebook = normalized
        elif "instagram.com" in host and not instagram:
            instagram = normalized
        elif normalized and not website:
            website = normalized
    return website, facebook, instagram

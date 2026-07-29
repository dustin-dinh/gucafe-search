from ingestion.normalization.addresses import normalize_address
from ingestion.normalization.names import normalize_name
from ingestion.normalization.phones import normalize_phone
from ingestion.normalization.urls import normalize_url


def test_vietnamese_name_normalization_keeps_display_accents() -> None:
    display, normalized, reduced = normalize_name("  Cà Phê  Mây – Quận 3 ")
    assert display == "Cà Phê Mây – Quận 3"
    assert normalized == "ca phe may quan 3"
    assert reduced == "may 3"


def test_phone_normalization_to_vietnam_country_code() -> None:
    assert normalize_phone("090 123 4567") == "+84901234567"
    assert normalize_phone("+84 90 123 4567") == "+84901234567"
    assert normalize_phone("not-a-phone") == ""


def test_address_and_url_normalization() -> None:
    assert (
        normalize_address("12 Nguyễn Huệ, Q. 1, TP.HCM")
        == "12 nguyễn huệ, quận 1, thành phố hồ chí minh"
    )
    assert (
        normalize_url("EXAMPLE.com/menu/?utm_source=test&a=1")
        == "https://example.com/menu?a=1"
    )

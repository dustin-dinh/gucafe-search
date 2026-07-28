from pytest import MonkeyPatch

from app.core.config import Settings


def test_cors_origins_accept_comma_separated_environment(
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "CORS_ORIGINS",
        "https://gucafe.vercel.app,http://localhost:5173",
    )
    settings = Settings(_env_file=None)
    assert settings.cors_origins == [
        "https://gucafe.vercel.app",
        "http://localhost:5173",
    ]


def test_unexpected_debug_value_stays_disabled(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("DEBUG", "release")
    assert Settings(_env_file=None).debug is False

from abc import ABC, abstractmethod

from app.schemas.cafe import Cafe, CafeFilters


class CafeRepository(ABC):
    @abstractmethod
    def list(self, filters: CafeFilters) -> tuple[list[Cafe], int]:
        """Return a page of cafes and the total count."""

    @abstractmethod
    def get_by_slug(self, slug: str) -> Cafe | None:
        """Return one cafe or None."""

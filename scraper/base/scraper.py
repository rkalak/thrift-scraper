from abc import ABC, abstractmethod
from scraper.models import ListingDetail


class BaseScraper(ABC):
    """Abstract base for platform scrapers."""

    platform_name: str = ""

    @abstractmethod
    async def discover_listings(self) -> list[dict]:
        """Phase 1: Discover listing IDs and basic metadata."""
        ...

    @abstractmethod
    async def fetch_listing_detail(self, listing_id: str) -> ListingDetail | None:
        """Phase 2: Fetch full listing detail including measurements."""
        ...

    @abstractmethod
    async def run(self, trigger_type: str = "manual") -> dict:
        """Full pipeline: discover -> fetch -> parse -> filter -> store."""
        ...

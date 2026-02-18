import asyncio
import logging
from playwright.async_api import BrowserContext
from scraper.base.rate_limiter import TokenBucketRateLimiter
from scraper.platforms.grailed.constants import GRAILED_LISTING_API
from scraper.config import RATE_LIMIT_RPS

logger = logging.getLogger(__name__)


class ListingFetcher:
    """Fetches individual listing details from Grailed's API using the browser context."""

    def __init__(self, context: BrowserContext):
        self._context = context
        self._rate_limiter = TokenBucketRateLimiter(rate=RATE_LIMIT_RPS)

    async def fetch(self, listing_id: int, retries: int = 3) -> dict | None:
        """Fetch listing detail JSON from /api/listings/{id}."""
        url = GRAILED_LISTING_API.format(listing_id=listing_id)

        for attempt in range(retries):
            await self._rate_limiter.acquire()
            try:
                page = await self._context.new_page()
                response = await page.goto(url, wait_until="load", timeout=15000)

                if response is None:
                    await page.close()
                    continue

                if response.status == 429:
                    wait = (2 ** attempt) * 5
                    logger.warning(f"Rate limited on listing {listing_id}, waiting {wait}s")
                    await page.close()
                    await asyncio.sleep(wait)
                    continue

                if response.status == 404:
                    logger.debug(f"Listing {listing_id} not found (404)")
                    await page.close()
                    return None

                if response.status != 200:
                    logger.warning(f"Listing {listing_id} returned status {response.status}")
                    await page.close()
                    continue

                text = await page.inner_text("body")
                await page.close()

                import json
                data = json.loads(text)
                return data

            except Exception as e:
                logger.warning(f"Error fetching listing {listing_id} (attempt {attempt + 1}): {e}")
                try:
                    await page.close()
                except:
                    pass
                if attempt < retries - 1:
                    await asyncio.sleep(2 ** attempt)

        logger.error(f"Failed to fetch listing {listing_id} after {retries} retries")
        return None

    async def fetch_batch(self, listing_ids: list[int], on_progress=None) -> dict[int, dict]:
        """Fetch a batch of listings sequentially with rate limiting."""
        results = {}
        total = len(listing_ids)

        for i, lid in enumerate(listing_ids):
            data = await self.fetch(lid)
            if data:
                results[lid] = data

            if on_progress and (i + 1) % 25 == 0:
                on_progress(i + 1, total, len(results))

        return results

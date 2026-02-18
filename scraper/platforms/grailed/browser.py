import asyncio
import json
import logging
from playwright.async_api import async_playwright, Page, Response
from scraper.models import AlgoliaHit
from scraper.platforms.grailed.constants import ALGOLIA_HOST, GRAILED_SHOP_URL
from scraper.config import MAX_SCROLLS_PER_SIZE, SIZES

logger = logging.getLogger(__name__)


class GrailedBrowser:
    """Uses Playwright to browse Grailed and intercept Algolia responses."""

    def __init__(self):
        self._playwright = None
        self._browser = None
        self._context = None
        self._hits: dict[int, AlgoliaHit] = {}

    async def start(self):
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=True)
        self._context = await self._browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )

    async def stop(self):
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    def _handle_algolia_response(self, response: Response):
        """Callback for intercepting Algolia search responses."""
        if ALGOLIA_HOST in response.url and "/1/indexes" in response.url:
            asyncio.ensure_future(self._parse_algolia_response(response))

    async def _parse_algolia_response(self, response: Response):
        try:
            data = await response.json()
            results = data.get("results", [])
            for result in results:
                hits = result.get("hits", [])
                for hit in hits:
                    hit_id = hit.get("id")
                    if hit_id is None:
                        continue
                    # Extract cover photo
                    cover_url = None
                    photos = hit.get("photos", [])
                    if photos:
                        cover_url = photos[0].get("url", "")

                    algolia_hit = AlgoliaHit(
                        id=hit_id,
                        title=hit.get("title", ""),
                        price=hit.get("price_i"),
                        measurement_count=hit.get("measurement_count", 0),
                        cover_photo_url=cover_url,
                        designer=hit.get("designer_names", ""),
                        size=hit.get("size", ""),
                    )
                    self._hits[hit_id] = algolia_hit
        except Exception as e:
            logger.debug(f"Failed to parse Algolia response: {e}")

    async def discover_listings(self) -> list[AlgoliaHit]:
        """Scroll through Grailed shop pages and collect listing IDs from Algolia."""
        self._hits = {}

        for size in SIZES:
            url = f"{GRAILED_SHOP_URL}?department=menswear&size={size}"
            logger.info(f"Browsing {url}")

            page = await self._context.new_page()
            page.on("response", self._handle_algolia_response)

            await page.goto(url, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(2)

            prev_count = 0
            stale_scrolls = 0
            for scroll_num in range(MAX_SCROLLS_PER_SIZE):
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(1.5)

                current_count = len(self._hits)
                if current_count == prev_count:
                    stale_scrolls += 1
                    if stale_scrolls >= 5:
                        logger.info(f"No new listings after {stale_scrolls} scrolls, stopping at {current_count} total hits")
                        break
                else:
                    stale_scrolls = 0
                prev_count = current_count

                if (scroll_num + 1) % 10 == 0:
                    logger.info(f"  Scroll {scroll_num + 1}: {current_count} unique listings collected")

            await page.close()
            logger.info(f"Size {size}: collected {len(self._hits)} unique listings total")

        # Sort: measurement_count > 0 first
        hits = sorted(self._hits.values(), key=lambda h: -(h.measurement_count or 0))
        logger.info(f"Total unique listings discovered: {len(hits)}")
        return hits

    @property
    def context(self):
        """Expose browser context for listing fetcher to use."""
        return self._context

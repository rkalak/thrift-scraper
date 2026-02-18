import asyncio
import json
import logging
import urllib.request
from playwright.async_api import async_playwright
from scraper.models import AlgoliaHit
from scraper.platforms.grailed.constants import ALGOLIA_APP_ID
from scraper.config import SIZES, MAX_ALGOLIA_PAGES

logger = logging.getLogger(__name__)

ALGOLIA_URL = f"https://{ALGOLIA_APP_ID}-dsn.algolia.net/1/indexes/Listing_production/query"

OUTERWEAR_CATEGORIES = [
    "category_path:outerwear.bombers",
    "category_path:outerwear.cloaks_capes",
    "category_path:outerwear.denim_jackets",
    "category_path:outerwear.heavy_coats",
    "category_path:outerwear.leather_jackets",
    "category_path:outerwear.light_jackets",
    "category_path:outerwear.parkas",
    "category_path:outerwear.raincoats",
    "category_path:outerwear.vests",
]

# Algolia caps at 1000 pages; actual limit set in config


class GrailedBrowser:
    """Uses Playwright to get Algolia API key, then queries Algolia directly."""

    def __init__(self):
        self._playwright = None
        self._browser = None
        self._context = None
        self._algolia_key = None
        self._hits: dict[int, AlgoliaHit] = {}

    async def start(self):
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=True)
        self._context = await self._browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )
        await self._fetch_algolia_key()

    async def stop(self):
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def _fetch_algolia_key(self):
        """Navigate to Grailed to capture the Algolia search key."""
        page = await self._context.new_page()

        key_captured = asyncio.Event()

        async def on_response(resp):
            if "/api/algolia/keys" in resp.url and resp.status == 200:
                try:
                    data = await resp.json()
                    self._algolia_key = data.get("data", {}).get("search_key", "")
                    if self._algolia_key:
                        key_captured.set()
                except Exception:
                    pass

        page.on("response", lambda r: asyncio.ensure_future(on_response(r)))
        await page.goto("https://www.grailed.com/shop", wait_until="networkidle", timeout=20000)
        await asyncio.sleep(2)

        if not key_captured.is_set():
            await asyncio.wait_for(key_captured.wait(), timeout=5)

        await page.close()

        if self._algolia_key:
            logger.info("Algolia API key captured successfully")
        else:
            raise RuntimeError("Failed to capture Algolia API key from Grailed")

    def _query_algolia(self, facet_filters: list, page: int = 0, hits_per_page: int = 40) -> dict:
        """Make a direct Algolia API request."""
        body = json.dumps({
            "query": "",
            "hitsPerPage": hits_per_page,
            "page": page,
            "facetFilters": facet_filters,
            "numericFilters": ["price_i>=0", "measurement_count>=1"],
        }).encode()

        req = urllib.request.Request(ALGOLIA_URL, data=body, method="POST", headers={
            "X-Algolia-Application-Id": ALGOLIA_APP_ID,
            "X-Algolia-API-Key": self._algolia_key,
            "Content-Type": "application/json",
        })

        resp = urllib.request.urlopen(req, timeout=15)
        return json.loads(resp.read())

    def _parse_algolia_hits(self, hits: list):
        """Parse Algolia hit objects into AlgoliaHit models."""
        for hit in hits:
            hit_id = hit.get("id")
            if hit_id is None:
                continue

            cover_url = None
            cover_photo = hit.get("cover_photo")
            if isinstance(cover_photo, dict):
                cover_url = cover_photo.get("url") or cover_photo.get("image_url")

            self._hits[hit_id] = AlgoliaHit(
                id=hit_id,
                title=hit.get("title", ""),
                price=hit.get("price_i"),
                measurement_count=hit.get("measurement_count", 0),
                cover_photo_url=cover_url,
                designer=hit.get("designer_names", ""),
                size=hit.get("size", ""),
            )

    async def discover_listings(self) -> list[AlgoliaHit]:
        """Query Algolia directly for outerwear listings in target sizes."""
        self._hits = {}

        for size in SIZES:
            facet_filters = [
                ["category:outerwear"],
                ["department:menswear"],
                [f"size:{size}"],
            ]

            logger.info(f"Querying Algolia for outerwear size {size}...")

            for page_num in range(MAX_ALGOLIA_PAGES):
                try:
                    data = self._query_algolia(facet_filters, page=page_num)
                    hits = data.get("hits", [])
                    nb_hits = data.get("nbHits", 0)
                    nb_pages = data.get("nbPages", 0)

                    if not hits:
                        break

                    self._parse_algolia_hits(hits)

                    if page_num == 0:
                        logger.info(f"  Size {size}: {nb_hits} total listings available ({nb_pages} pages)")

                    if (page_num + 1) % 10 == 0:
                        logger.info(f"  Page {page_num + 1}/{nb_pages}: {len(self._hits)} unique listings collected")

                    if page_num + 1 >= nb_pages:
                        break

                    # Small delay between pages
                    await asyncio.sleep(0.2)

                except Exception as e:
                    logger.warning(f"Algolia query failed on page {page_num}: {e}")
                    await asyncio.sleep(2)
                    continue

            logger.info(f"Size {size}: collected {len(self._hits)} unique listings total")

        # Sort: measurement_count > 0 first
        hits = sorted(self._hits.values(), key=lambda h: -(h.measurement_count or 0))
        logger.info(f"Total unique listings discovered: {len(hits)}")
        return hits

    @property
    def context(self):
        """Expose browser context for listing fetcher to use."""
        return self._context

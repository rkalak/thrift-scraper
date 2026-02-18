import logging
from scraper.base.scraper import BaseScraper
from scraper.platforms.grailed.browser import GrailedBrowser
from scraper.platforms.grailed.listing_fetcher import ListingFetcher
from scraper.platforms.grailed.parser import parse_listing
from scraper.models import ListingDetail
from scraper.db import (
    get_connection, get_platform_id, upsert_listing, upsert_photos,
    upsert_measurements, start_scrape_run, complete_scrape_run,
)
from scraper.config import MAX_LENGTH_INCHES

logger = logging.getLogger(__name__)


class GrailedScraper(BaseScraper):
    platform_name = "grailed"

    def __init__(self):
        self._browser = GrailedBrowser()

    async def discover_listings(self) -> list[dict]:
        hits = await self._browser.discover_listings()
        return [h.model_dump() for h in hits]

    async def fetch_listing_detail(self, listing_id: str) -> ListingDetail | None:
        fetcher = ListingFetcher(self._browser.context)
        raw = await fetcher.fetch(int(listing_id))
        if raw:
            return parse_listing(raw)
        return None

    async def run(self, trigger_type: str = "manual") -> dict:
        conn = get_connection()
        platform_id = get_platform_id(conn, self.platform_name)
        run_id = start_scrape_run(conn, platform_id, trigger_type)

        stats = {"found": 0, "new": 0, "updated": 0, "filtered": 0}

        try:
            await self._browser.start()

            # Phase 1: Discover
            logger.info("Phase 1: Discovering listings via Algolia interception...")
            hits = await self._browser.discover_listings()
            stats["found"] = len(hits)
            logger.info(f"Discovered {len(hits)} listings")

            if not hits:
                complete_scrape_run(conn, run_id, stats)
                await self._browser.stop()
                conn.close()
                return stats

            # Phase 2: Fetch details
            logger.info("Phase 2: Fetching listing details...")
            fetcher = ListingFetcher(self._browser.context)

            def on_progress(done, total, fetched):
                logger.info(f"  Progress: {done}/{total} requests, {fetched} successful")

            listing_ids = [h.id for h in hits]
            raw_listings = await fetcher.fetch_batch(listing_ids, on_progress=on_progress)
            logger.info(f"Fetched details for {len(raw_listings)} listings")

            # Phase 3: Parse, filter, store
            logger.info("Phase 3: Parsing, filtering, and storing...")
            for lid, raw in raw_listings.items():
                detail = parse_listing(raw)
                if detail is None:
                    continue

                # Filter: only keep listings with length <= max
                if detail.length_inches is not None and detail.length_inches > MAX_LENGTH_INCHES:
                    stats["filtered"] += 1
                    continue

                # If no length data at all, still include (user might want to see them)
                # But mark them distinctly by having length_inches = None

                # Check if listing already exists
                existing = conn.execute(
                    "SELECT id FROM listings WHERE platform_id = ? AND external_id = ?",
                    (platform_id, detail.external_id)
                ).fetchone()

                listing_data = {
                    "platform_id": platform_id,
                    "external_id": detail.external_id,
                    "url": detail.url,
                    "title": detail.title,
                    "description": detail.description,
                    "designer": detail.designer,
                    "category": detail.category,
                    "department": detail.department,
                    "size": detail.size,
                    "price_cents": detail.price_cents,
                    "condition": detail.condition,
                    "color": detail.color,
                    "seller_username": detail.seller_username,
                    "length_inches": detail.length_inches,
                    "chest_inches": detail.chest_inches,
                    "shoulders_inches": detail.shoulders_inches,
                    "sleeve_inches": detail.sleeve_inches,
                    "length_source": detail.length_source,
                    "cover_photo_url": detail.cover_photo_url,
                    "is_sold": 1 if detail.is_sold else 0,
                    "measurement_count": detail.measurement_count,
                }

                row_id = upsert_listing(conn, listing_data)

                # Get the actual row id for the upserted listing
                row = conn.execute(
                    "SELECT id FROM listings WHERE platform_id = ? AND external_id = ?",
                    (platform_id, detail.external_id)
                ).fetchone()
                db_listing_id = row["id"]

                # Upsert photos
                photos_data = [p.model_dump() for p in detail.photos]
                upsert_photos(conn, db_listing_id, photos_data)

                # Upsert measurements
                measurements_data = [m.model_dump() for m in detail.measurements]
                upsert_measurements(conn, db_listing_id, measurements_data)

                if existing:
                    stats["updated"] += 1
                else:
                    stats["new"] += 1

            conn.commit()
            complete_scrape_run(conn, run_id, stats)
            logger.info(f"Scrape complete: {stats}")

        except Exception as e:
            logger.error(f"Scrape failed: {e}", exc_info=True)
            complete_scrape_run(conn, run_id, stats, error=str(e))
            raise
        finally:
            await self._browser.stop()
            conn.close()

        return stats

import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from scraper.platforms.grailed.scraper import GrailedScraper
from scraper.config import SCHEDULE_INTERVAL_HOURS

logger = logging.getLogger(__name__)


async def run_scrape_job():
    logger.info("Scheduled scrape starting...")
    scraper = GrailedScraper()
    try:
        stats = await scraper.run(trigger_type="scheduled")
        logger.info(f"Scheduled scrape completed: {stats}")
    except Exception as e:
        logger.error(f"Scheduled scrape failed: {e}", exc_info=True)


def start_scheduler():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        run_scrape_job,
        "interval",
        hours=SCHEDULE_INTERVAL_HOURS,
        id="grailed_scrape",
        name="Grailed Scrape",
        misfire_grace_time=3600,
    )
    scheduler.start()
    logger.info(f"Scheduler started. Running every {SCHEDULE_INTERVAL_HOURS} hours.")

    # Run once immediately
    loop = asyncio.get_event_loop()
    loop.create_task(run_scrape_job())

    return scheduler

import argparse
import asyncio
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Grailed Automation Scraper")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--init-db", action="store_true", help="Initialize the database schema")
    group.add_argument("--once", action="store_true", help="Run a single scrape")
    group.add_argument("--schedule", action="store_true", help="Start the periodic scheduler")
    args = parser.parse_args()

    if args.init_db:
        from scraper.db import init_db
        init_db()
        return

    if args.once:
        from scraper.platforms.grailed.scraper import GrailedScraper
        scraper = GrailedScraper()
        stats = asyncio.run(scraper.run(trigger_type="manual"))
        logger.info(f"Single scrape completed: {stats}")
        return

    if args.schedule:
        from scraper.scheduler import start_scheduler

        async def run_forever():
            start_scheduler()
            logger.info("Scheduler running. Press Ctrl+C to stop.")
            while True:
                await asyncio.sleep(3600)

        try:
            asyncio.run(run_forever())
        except KeyboardInterrupt:
            logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()

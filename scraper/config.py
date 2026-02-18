import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "grailed.db"

# Scraper settings
MAX_LENGTH_INCHES = float(os.getenv("MAX_LENGTH_INCHES", "24.0"))
SIZES = os.getenv("SIZES", "l,xl").split(",")
RATE_LIMIT_RPS = float(os.getenv("RATE_LIMIT_RPS", "0.5"))
MAX_SCROLLS_PER_SIZE = int(os.getenv("MAX_SCROLLS_PER_SIZE", "50"))
SCHEDULE_INTERVAL_HOURS = int(os.getenv("SCHEDULE_INTERVAL_HOURS", "4"))

# Measurement sanity bounds
MIN_LENGTH_INCHES = 10.0
MAX_SANE_LENGTH_INCHES = 50.0

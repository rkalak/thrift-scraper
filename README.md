# Grailed Cropped Jacket Finder

Find cropped/short-fit jackets and outerwear on Grailed with length measurements of 24" or below.

## How It Works

1. **Scraper** uses Playwright to browse Grailed's shop pages, intercepts Algolia search responses to discover listings, then fetches individual listing details via the API
2. **Measurement extraction** from both structured measurement fields AND description text (regex parsing)
3. **SQLite database** stores qualifying listings with full metadata, photos, and measurements
4. **Next.js web app** provides a browsable interface with filters, search, and detail modals

## Quick Start

```bash
# 1. Setup
bash scripts/setup.sh

# 2. Run a scrape
python3 -m scraper.main --once

# 3. Start the web app
cd web && npm run dev
# Open http://localhost:3000
```

## Commands

```bash
# Initialize database only
python3 -m scraper.main --init-db

# Single scrape run
python3 -m scraper.main --once

# Start periodic scheduler (every 4 hours)
python3 -m scraper.main --schedule

# Start web app
cd web && npm run dev
```

## Configuration

Copy `.env.example` to `.env` and adjust:

| Variable | Default | Description |
|---|---|---|
| `MAX_LENGTH_INCHES` | 24.0 | Max length to keep |
| `SIZES` | l,xl | Sizes to scrape (comma-separated) |
| `RATE_LIMIT_RPS` | 0.5 | API requests per second |
| `MAX_SCROLLS_PER_SIZE` | 50 | Max page scrolls per size |
| `SCHEDULE_INTERVAL_HOURS` | 4 | Hours between scheduled scrapes |

## Architecture

- **scraper/**: Python async scraper with Playwright browser automation
- **web/**: Next.js 14 app with server-side SQLite queries and Tailwind UI
- **data/**: SQLite database (auto-created, gitignored)

Designed for future expansion to Depop and Vestiaire Collective.

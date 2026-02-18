#!/bin/bash
set -e
cd "$(dirname "$0")/.."
python3 -m scraper.main --once

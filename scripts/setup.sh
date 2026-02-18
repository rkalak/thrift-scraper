#!/bin/bash
set -e

echo "=== Grailed Automation Setup ==="

cd "$(dirname "$0")/.."

# Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
python3 -m playwright install chromium

# Initialize database
echo "Initializing database..."
python3 -m scraper.main --init-db

# Node.js dependencies
echo "Installing Node.js dependencies..."
cd web
npm install
cd ..

# Copy env if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env from .env.example"
fi

echo ""
echo "=== Setup complete ==="
echo "Run the scraper:  python3 -m scraper.main --once"
echo "Run the web app:  cd web && npm run dev"

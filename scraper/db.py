import sqlite3
from pathlib import Path
from scraper.config import DB_PATH, DATA_DIR


def get_connection(readonly: bool = False) -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    uri = f"file:{DB_PATH}"
    if readonly:
        uri += "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS platforms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            base_url TEXT NOT NULL
        );

        INSERT OR IGNORE INTO platforms (name, base_url) VALUES
            ('grailed', 'https://www.grailed.com'),
            ('depop', 'https://www.depop.com'),
            ('vestiaire', 'https://www.vestiairecollective.com');

        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform_id INTEGER NOT NULL REFERENCES platforms(id),
            external_id TEXT NOT NULL,
            url TEXT,
            title TEXT,
            description TEXT,
            designer TEXT,
            category TEXT,
            department TEXT,
            size TEXT,
            price_cents INTEGER,
            condition TEXT,
            color TEXT,
            seller_username TEXT,
            length_inches REAL,
            chest_inches REAL,
            shoulders_inches REAL,
            sleeve_inches REAL,
            length_source TEXT,
            cover_photo_url TEXT,
            is_sold INTEGER DEFAULT 0,
            measurement_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            UNIQUE(platform_id, external_id)
        );

        CREATE INDEX IF NOT EXISTS idx_listings_length ON listings(length_inches);
        CREATE INDEX IF NOT EXISTS idx_listings_platform ON listings(platform_id);
        CREATE INDEX IF NOT EXISTS idx_listings_size ON listings(size);
        CREATE INDEX IF NOT EXISTS idx_listings_price ON listings(price_cents);

        CREATE TABLE IF NOT EXISTS listing_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
            url TEXT NOT NULL,
            width INTEGER,
            height INTEGER,
            position INTEGER DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_photos_listing ON listing_photos(listing_id);

        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
            measurement_type TEXT NOT NULL,
            value_inches REAL NOT NULL,
            source TEXT NOT NULL,
            raw_text TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_measurements_listing ON measurements(listing_id);

        CREATE TABLE IF NOT EXISTS scrape_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform_id INTEGER NOT NULL REFERENCES platforms(id),
            started_at TEXT DEFAULT (datetime('now')),
            completed_at TEXT,
            status TEXT DEFAULT 'running',
            trigger_type TEXT DEFAULT 'manual',
            listings_found INTEGER DEFAULT 0,
            listings_new INTEGER DEFAULT 0,
            listings_updated INTEGER DEFAULT 0,
            listings_filtered INTEGER DEFAULT 0,
            error_message TEXT
        );
    """)

    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")


def upsert_listing(conn: sqlite3.Connection, data: dict) -> int:
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO listings (
            platform_id, external_id, url, title, description, designer,
            category, department, size, price_cents, condition, color,
            seller_username, length_inches, chest_inches, shoulders_inches,
            sleeve_inches, length_source, cover_photo_url, is_sold,
            measurement_count, updated_at
        ) VALUES (
            :platform_id, :external_id, :url, :title, :description, :designer,
            :category, :department, :size, :price_cents, :condition, :color,
            :seller_username, :length_inches, :chest_inches, :shoulders_inches,
            :sleeve_inches, :length_source, :cover_photo_url, :is_sold,
            :measurement_count, datetime('now')
        )
        ON CONFLICT(platform_id, external_id) DO UPDATE SET
            url=excluded.url, title=excluded.title, description=excluded.description,
            designer=excluded.designer, category=excluded.category,
            department=excluded.department, size=excluded.size,
            price_cents=excluded.price_cents, condition=excluded.condition,
            color=excluded.color, seller_username=excluded.seller_username,
            length_inches=excluded.length_inches, chest_inches=excluded.chest_inches,
            shoulders_inches=excluded.shoulders_inches, sleeve_inches=excluded.sleeve_inches,
            length_source=excluded.length_source, cover_photo_url=excluded.cover_photo_url,
            is_sold=excluded.is_sold, measurement_count=excluded.measurement_count,
            updated_at=datetime('now')
    """, data)
    return cur.lastrowid


def upsert_photos(conn: sqlite3.Connection, listing_id: int, photos: list[dict]):
    conn.execute("DELETE FROM listing_photos WHERE listing_id = ?", (listing_id,))
    for photo in photos:
        conn.execute("""
            INSERT INTO listing_photos (listing_id, url, width, height, position)
            VALUES (?, ?, ?, ?, ?)
        """, (listing_id, photo["url"], photo.get("width"), photo.get("height"), photo.get("position", 0)))


def upsert_measurements(conn: sqlite3.Connection, listing_id: int, measurements: list[dict]):
    conn.execute("DELETE FROM measurements WHERE listing_id = ?", (listing_id,))
    for m in measurements:
        conn.execute("""
            INSERT INTO measurements (listing_id, measurement_type, value_inches, source, raw_text)
            VALUES (?, ?, ?, ?, ?)
        """, (listing_id, m["measurement_type"], m["value_inches"], m["source"], m.get("raw_text")))


def get_platform_id(conn: sqlite3.Connection, name: str) -> int:
    row = conn.execute("SELECT id FROM platforms WHERE name = ?", (name,)).fetchone()
    return row["id"] if row else None


def start_scrape_run(conn: sqlite3.Connection, platform_id: int, trigger_type: str = "manual") -> int:
    cur = conn.execute(
        "INSERT INTO scrape_runs (platform_id, trigger_type) VALUES (?, ?)",
        (platform_id, trigger_type)
    )
    conn.commit()
    return cur.lastrowid


def complete_scrape_run(conn: sqlite3.Connection, run_id: int, stats: dict, error: str = None):
    status = "error" if error else "completed"
    conn.execute("""
        UPDATE scrape_runs SET
            completed_at = datetime('now'),
            status = ?,
            listings_found = ?,
            listings_new = ?,
            listings_updated = ?,
            listings_filtered = ?,
            error_message = ?
        WHERE id = ?
    """, (
        status,
        stats.get("found", 0),
        stats.get("new", 0),
        stats.get("updated", 0),
        stats.get("filtered", 0),
        error,
        run_id
    ))
    conn.commit()

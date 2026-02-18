import { getDb } from "./db";
import type {
  Listing,
  ListingDetail,
  ListingPhoto,
  Measurement,
  ListingsParams,
  ListingsResponse,
  StatsResponse,
  ScrapeRun,
} from "./types";

export function getListings(params: ListingsParams): ListingsResponse {
  const db = getDb();
  const page = params.page || 1;
  const perPage = params.per_page || 24;
  const offset = (page - 1) * perPage;

  const conditions: string[] = ["1=1"];
  const bindings: any[] = [];

  if (params.size && params.size !== "all") {
    conditions.push("LOWER(size) = ?");
    bindings.push(params.size.toLowerCase());
  }

  if (params.max_length !== undefined) {
    conditions.push("length_inches IS NOT NULL AND length_inches <= ?");
    bindings.push(params.max_length);
  }

  if (params.has_length) {
    conditions.push("length_inches IS NOT NULL");
  }

  if (params.min_price !== undefined) {
    conditions.push("price_cents >= ?");
    bindings.push(params.min_price * 100);
  }

  if (params.max_price !== undefined) {
    conditions.push("price_cents <= ?");
    bindings.push(params.max_price * 100);
  }

  if (params.keyword) {
    conditions.push(
      "(LOWER(title) LIKE ? OR LOWER(description) LIKE ? OR LOWER(designer) LIKE ?)"
    );
    const kw = `%${params.keyword.toLowerCase()}%`;
    bindings.push(kw, kw, kw);
  }

  const where = conditions.join(" AND ");

  let orderBy = "updated_at DESC";
  switch (params.sort) {
    case "price_asc":
      orderBy = "price_cents ASC";
      break;
    case "price_desc":
      orderBy = "price_cents DESC";
      break;
    case "length_asc":
      orderBy = "length_inches ASC NULLS LAST";
      break;
    case "length_desc":
      orderBy = "length_inches DESC NULLS LAST";
      break;
    case "newest":
      orderBy = "updated_at DESC";
      break;
  }

  const countRow = db
    .prepare(`SELECT COUNT(*) as total FROM listings WHERE ${where}`)
    .get(...bindings) as { total: number };

  const listings = db
    .prepare(
      `SELECT * FROM listings WHERE ${where} ORDER BY ${orderBy} LIMIT ? OFFSET ?`
    )
    .all(...bindings, perPage, offset) as Listing[];

  return {
    listings,
    total: countRow.total,
    page,
    per_page: perPage,
    total_pages: Math.ceil(countRow.total / perPage),
  };
}

export function getListingById(id: number): ListingDetail | null {
  const db = getDb();

  const listing = db
    .prepare("SELECT * FROM listings WHERE id = ?")
    .get(id) as Listing | undefined;

  if (!listing) return null;

  const photos = db
    .prepare(
      "SELECT * FROM listing_photos WHERE listing_id = ? ORDER BY position"
    )
    .all(id) as ListingPhoto[];

  const measurements = db
    .prepare("SELECT * FROM measurements WHERE listing_id = ?")
    .all(id) as Measurement[];

  return { ...listing, photos, measurements };
}

export function getStats(): StatsResponse {
  const db = getDb();

  const totalRow = db
    .prepare("SELECT COUNT(*) as total FROM listings")
    .get() as { total: number };

  const withLengthRow = db
    .prepare(
      "SELECT COUNT(*) as count FROM listings WHERE length_inches IS NOT NULL"
    )
    .get() as { count: number };

  const avgRow = db
    .prepare(
      "SELECT AVG(length_inches) as avg_length FROM listings WHERE length_inches IS NOT NULL"
    )
    .get() as { avg_length: number | null };

  const priceRow = db
    .prepare(
      "SELECT MIN(price_cents) as min_price, MAX(price_cents) as max_price FROM listings WHERE price_cents IS NOT NULL"
    )
    .get() as { min_price: number | null; max_price: number | null };

  const lastScrape = db
    .prepare(
      "SELECT * FROM scrape_runs ORDER BY started_at DESC LIMIT 1"
    )
    .get() as ScrapeRun | undefined;

  return {
    total_listings: totalRow.total,
    with_length: withLengthRow.count,
    average_length: avgRow.avg_length
      ? Math.round(avgRow.avg_length * 10) / 10
      : null,
    price_range:
      priceRow.min_price !== null && priceRow.max_price !== null
        ? { min: priceRow.min_price / 100, max: priceRow.max_price / 100 }
        : null,
    last_scrape: lastScrape || null,
  };
}

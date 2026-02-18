export interface Listing {
  id: number;
  platform_id: number;
  external_id: string;
  url: string | null;
  title: string | null;
  description: string | null;
  designer: string | null;
  category: string | null;
  department: string | null;
  size: string | null;
  price_cents: number | null;
  condition: string | null;
  color: string | null;
  seller_username: string | null;
  length_inches: number | null;
  chest_inches: number | null;
  shoulders_inches: number | null;
  sleeve_inches: number | null;
  length_source: "structured" | "description_parsed" | "both" | null;
  cover_photo_url: string | null;
  is_sold: number;
  measurement_count: number;
  created_at: string;
  updated_at: string;
}

export interface ListingPhoto {
  id: number;
  listing_id: number;
  url: string;
  width: number | null;
  height: number | null;
  position: number;
}

export interface Measurement {
  id: number;
  listing_id: number;
  measurement_type: string;
  value_inches: number;
  source: string;
  raw_text: string | null;
}

export interface ListingDetail extends Listing {
  photos: ListingPhoto[];
  measurements: Measurement[];
}

export interface ScrapeRun {
  id: number;
  platform_id: number;
  started_at: string;
  completed_at: string | null;
  status: string;
  trigger_type: string;
  listings_found: number;
  listings_new: number;
  listings_updated: number;
  listings_filtered: number;
  error_message: string | null;
}

export interface StatsResponse {
  total_listings: number;
  with_length: number;
  average_length: number | null;
  price_range: { min: number; max: number } | null;
  last_scrape: ScrapeRun | null;
}

export interface ListingsResponse {
  listings: Listing[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface ListingsParams {
  page?: number;
  per_page?: number;
  size?: string;
  max_length?: number;
  min_price?: number;
  max_price?: number;
  keyword?: string;
  sort?: string;
  has_length?: boolean;
}

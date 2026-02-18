import logging
from scraper.models import ListingDetail, Measurement, Photo
from scraper.measurement_parser import parse_measurements_from_text
from scraper.platforms.grailed.constants import MEASUREMENT_TYPE_IDS, GRAILED_BASE_URL

logger = logging.getLogger(__name__)


def parse_listing(raw: dict) -> ListingDetail | None:
    """Parse a Grailed API listing response into a ListingDetail model."""
    try:
        listing_data = raw.get("data", raw)

        external_id = str(listing_data.get("id", ""))
        if not external_id:
            return None

        # Extract photos
        photos = []
        for i, photo in enumerate(listing_data.get("photos", [])):
            url = photo.get("url", "")
            if url:
                photos.append(Photo(
                    url=url,
                    width=photo.get("width"),
                    height=photo.get("height"),
                    position=i,
                ))

        # Extract structured measurements
        structured_measurements = []
        measurement_map = {}  # type_name -> value

        for m in listing_data.get("measurements", []):
            type_id = m.get("measurement_type_id")
            value_raw = m.get("inches") or m.get("value")
            if type_id in MEASUREMENT_TYPE_IDS and value_raw is not None:
                try:
                    value = float(value_raw)
                    type_name = MEASUREMENT_TYPE_IDS[type_id]
                    structured_measurements.append(Measurement(
                        measurement_type=type_name,
                        value_inches=value,
                        source="structured",
                        raw_text=f"{type_name}: {value}\"",
                    ))
                    measurement_map[type_name] = value
                except (ValueError, TypeError):
                    continue

        # Parse measurements from description
        description = listing_data.get("description", "")
        desc_measurements = parse_measurements_from_text(description)

        # Reconcile: structured takes priority, description fills gaps
        all_measurements = list(structured_measurements)
        for dm in desc_measurements:
            if dm.measurement_type not in measurement_map:
                all_measurements.append(dm)
                measurement_map[dm.measurement_type] = dm.value_inches

        # Determine length source
        length_inches = measurement_map.get("length")
        length_source = None
        if length_inches is not None:
            has_structured = any(
                m.measurement_type == "length" and m.source == "structured"
                for m in all_measurements
            )
            has_parsed = any(
                m.measurement_type == "length" and m.source == "description_parsed"
                for m in all_measurements
            )
            if has_structured and has_parsed:
                length_source = "both"
            elif has_structured:
                length_source = "structured"
            elif has_parsed:
                length_source = "description_parsed"

        # Build cover photo URL
        cover_url = photos[0].url if photos else None

        # Extract seller info
        seller = listing_data.get("seller", {})

        # Build URL
        slug = listing_data.get("slug", "")
        url = f"{GRAILED_BASE_URL}/listings/{external_id}-{slug}" if slug else f"{GRAILED_BASE_URL}/listings/{external_id}"

        return ListingDetail(
            external_id=external_id,
            url=url,
            title=listing_data.get("title", ""),
            description=description,
            designer=listing_data.get("designer", {}).get("name", "") if isinstance(listing_data.get("designer"), dict) else str(listing_data.get("designer", "")),
            category=listing_data.get("category", ""),
            department=listing_data.get("department", ""),
            size=listing_data.get("size", ""),
            price_cents=int(listing_data.get("price", 0) * 100) if listing_data.get("price") else None,
            condition=listing_data.get("condition", ""),
            color=listing_data.get("color", ""),
            seller_username=seller.get("username", "") if isinstance(seller, dict) else "",
            length_inches=length_inches,
            chest_inches=measurement_map.get("chest"),
            shoulders_inches=measurement_map.get("shoulders"),
            sleeve_inches=measurement_map.get("sleeve"),
            length_source=length_source,
            cover_photo_url=cover_url,
            is_sold=listing_data.get("sold", False),
            measurement_count=len(listing_data.get("measurements", [])),
            photos=photos,
            measurements=all_measurements,
        )

    except Exception as e:
        logger.error(f"Failed to parse listing: {e}")
        return None

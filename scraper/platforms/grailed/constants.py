GRAILED_BASE_URL = "https://www.grailed.com"
GRAILED_SHOP_URL = "https://www.grailed.com/shop/outerwear"
GRAILED_LISTING_API = "https://www.grailed.com/api/listings/{listing_id}"

ALGOLIA_APP_ID = "MNRWEFSS2Q"
ALGOLIA_HOST = f"{ALGOLIA_APP_ID}-dsn.algolia.net"

# Measurement type IDs from Grailed's API (tops/outerwear)
MEASUREMENT_TYPE_IDS = {
    1: "chest",
    2: "length",
    3: "shoulders",
    4: "sleeve",
}

MEASUREMENT_TYPE_NAMES = {v: k for k, v in MEASUREMENT_TYPE_IDS.items()}

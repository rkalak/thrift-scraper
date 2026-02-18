import re
from scraper.config import MIN_LENGTH_INCHES, MAX_SANE_LENGTH_INCHES
from scraper.models import Measurement

# Patterns match various description formats for measurements.
# Each pattern captures the measurement value as a named group 'value'.
# We handle: "length: 23\"", "length 22.5 inches", "24in length",
# "length - 23", "L: 23", "length: 23 in", etc.

MEASUREMENT_PATTERNS = {
    "length": [
        # "length: 23"", "length: 23\"", "length: 23 inches", "length: 23in"
        r'(?:length|body\s*length)\s*[:=\-–]\s*(?:approx\.?\s*)?(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
        # "23" length", "23in length", "23 inch length"
        r'(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")\s*(?:body\s*)?length',
        # "L: 23", "L - 23" (common shorthand)
        r'\bL\s*[:=\-–]\s*(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
        # "length 23"
        r'(?:length|body\s*length)\s+(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")',
    ],
    "chest": [
        r'(?:chest|pit.to.pit|p2p|ptp)\s*[:=\-–]\s*(?:approx\.?\s*)?(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
        r'(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")\s*(?:chest|pit.to.pit|p2p)',
        r'\bC\s*[:=\-–]\s*(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
    ],
    "shoulders": [
        r'(?:shoulders?|shoulder.to.shoulder|s2s)\s*[:=\-–]\s*(?:approx\.?\s*)?(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
        r'(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")\s*(?:shoulders?|shoulder.to.shoulder)',
        r'\bS\s*[:=\-–]\s*(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
    ],
    "sleeve": [
        r'(?:sleeve|sleeve\s*length)\s*[:=\-–]\s*(?:approx\.?\s*)?(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")?',
        r'(\d+(?:\.\d+)?)\s*(?:"|\'\'|in(?:ches)?|")\s*sleeve',
    ],
}

SANITY_BOUNDS = {
    "length": (MIN_LENGTH_INCHES, MAX_SANE_LENGTH_INCHES),
    "chest": (15.0, 35.0),
    "shoulders": (14.0, 30.0),
    "sleeve": (20.0, 40.0),
}


def parse_measurements_from_text(text: str) -> list[Measurement]:
    if not text:
        return []

    results = []
    text_lower = text.lower()
    seen_types = set()

    for mtype, patterns in MEASUREMENT_PATTERNS.items():
        if mtype in seen_types:
            continue
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    value = float(match.group(1))
                except (ValueError, IndexError):
                    continue

                lo, hi = SANITY_BOUNDS.get(mtype, (0, 100))
                if lo <= value <= hi:
                    results.append(Measurement(
                        measurement_type=mtype,
                        value_inches=value,
                        source="description_parsed",
                        raw_text=match.group(0).strip(),
                    ))
                    seen_types.add(mtype)
                    break

    return results

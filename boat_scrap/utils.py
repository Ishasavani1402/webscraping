"""Small helper functions used by the other files."""

from urllib.parse import urlparse

from config import BASE_URL, CATEGORIES


def to_number(text):
    """'1,299' -> 1299.0 (returns None if it is not a number)."""
    if text is None:
        return None
    try:
        return float(str(text).strip().replace(",", ""))
    except ValueError:
        return None


def resolve_category_url(user_input: str) -> tuple[str, str]:
    """
    Turn what the user typed into (collection_url, category_label).

    'earbuds'                      -> .../collections/wireless-earbuds
    'https://...collections/xyz'   -> used as-is
    """
    user_input = user_input.strip()

    if user_input.startswith("http"):
        url = user_input.split("?")[0].rstrip("/")
        return url, urlparse(url).path.rstrip("/").split("/")[-1]

    key = user_input.lower()
    slug = CATEGORIES.get(key, key.replace(" ", "-"))
    return f"{BASE_URL}/collections/{slug}", key
"""Settings in one place. Change values here, not in the other files."""

from pathlib import Path

BASE_URL = "https://www.boat-lifestyle.com"
OUTPUT_CSV = Path("boat_products.csv")

MAX_PAGES = 15          # safety limit per category
HEADLESS = False         # set False to watch the browser while debugging
SCROLL_PAUSE = 1.2      # seconds to wait between scrolls
PAGE_TIMEOUT_MS = 60000

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

# Friendly name -> collection slug on the site.
# Unknown names are tried as slugs directly; you can also paste a full URL.
CATEGORIES = {
    "earbuds": "wireless-earbuds",
    "headphones": "headphones",
    "neckbands": "neckbands",
    "smartwatches": "smart-watches",
    "speakers": "wireless-speakers",
    "soundbars": "soundbars",
    "chargers": "chargers",
    "cables": "cables",
    "trimmers": "trimmers",
}

# CSV column order
COLUMNS = [
    "scraped_at",
    "category_input",
    "category_name",
    "product_name",
    "price",
    "mrp",
    "discount_pct",
    "rating",
    "product_url",
]
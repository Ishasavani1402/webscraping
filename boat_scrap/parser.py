"""
HTML -> product rows (BeautifulSoup only, no browser here).

Strategy: don't depend on boAt's CSS class names for the card.
Find every product link, climb up to the container that holds a price,
then pull the fields out of that container.
"""

import re
from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from config import BASE_URL
from utils import to_number

PRICE_RE = re.compile(r"(?:₹|Rs\.?)\s*([\d,]+(?:\.\d+)?)")
DISCOUNT_RE = re.compile(r"(\d{1,2})\s*%\s*(?:off)?", re.I)


def find_card(anchor):
    """Climb up from a product link until the container includes a price."""
    node = anchor
    for _ in range(7):
        if node.parent is None:
            break
        node = node.parent
        text = node.get_text(" ", strip=True)
        if "₹" in text or "Rs" in text:
            return node
    return None


def extract_name(card, anchor):
    for tag in ("h1", "h2", "h3", "h4", "h5"):
        el = card.find(tag)
        if el and el.get_text(strip=True):
            return el.get_text(" ", strip=True)

    for attr in ("title", "aria-label"):
        if anchor.get(attr):
            return anchor[attr].strip()

    img = card.find("img", alt=True)
    if img and img["alt"].strip():
        return img["alt"].strip()

    text = anchor.get_text(" ", strip=True)
    return text if text and "₹" not in text else None


def extract_prices(card_text):
    """Return (price, mrp). Lowest amount = selling price, highest = MRP."""
    amounts = [to_number(p) for p in PRICE_RE.findall(card_text)]
    amounts = [a for a in amounts if a]
    if not amounts:
        return None, None
    price = min(amounts)
    mrp = max(amounts) if len(amounts) > 1 else None
    return price, mrp


def extract_discount(card_text, price, mrp):
    """Use the '% off' badge if shown, else calculate from MRP and price."""
    match = DISCOUNT_RE.search(card_text)
    if match:
        return float(match.group(1))
    if price and mrp and mrp > price:
        return round((mrp - price) / mrp * 100, 1)
    return None


def extract_rating(card):
    """
    boAt markup:
      <div class="rating__stars" data-rating="4.8" aria-label="4.75 out of 5.0 stars">
      <div class="rating__stars no-reviews" data-rating="Be first to review">
    """
    stars = card.select_one(".rating__stars")
    if stars is None or "no-reviews" in (stars.get("class") or []):
        return None

    # aria-label is more precise (4.75) than data-rating (4.8)
    match = re.search(r"([\d.]+)\s*out of", stars.get("aria-label", ""))
    if match:
        return float(match.group(1))

    try:
        return float(stars.get("data-rating", ""))
    except ValueError:
        return None


def parse_card(card, anchor, category_input, category_name):
    text = card.get_text(" ", strip=True)

    name = extract_name(card, anchor)
    if not name:
        return None

    price, mrp = extract_prices(text)

    return {
        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "category_input": category_input,
        "category_name": category_name,
        "product_name": name,
        "price": price,
        "mrp": mrp,
        "discount_pct": extract_discount(text, price, mrp),
        "rating": extract_rating(card),
        "product_url": urljoin(BASE_URL, anchor["href"].split("?")[0]),
    }


def parse_products(html, category_input, fallback_category):
    """Main entry: full page HTML -> list of product dicts."""
    soup = BeautifulSoup(html, "html.parser")

    h1 = soup.find("h1")
    category_name = h1.get_text(" ", strip=True) if h1 else fallback_category

    products, seen = [], set()
    for anchor in soup.select('a[href*="/products/"]'):
        url = anchor["href"].split("?")[0]
        if url in seen:
            continue

        card = find_card(anchor)
        if card is None:
            continue

        row = parse_card(card, anchor, category_input, category_name)
        if row and row["price"]:
            seen.add(url)
            products.append(row)

    return products
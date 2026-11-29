import re
from difflib import get_close_matches
from urllib.parse import urlparse, parse_qs, urljoin

from config import ALIAS_TO_BRAND, ALL_KNOWN_BRANDS, GENERIC_WORDS


def clean_text(text):
    return re.sub(r"\s+", " ", text or "").strip()


def to_float(text):
    if not text:
        return None
    match = re.search(r"\d[\d,]*(?:\.\d+)?", str(text))
    if not match:
        return None
    try:
        return float(match.group().replace(",", ""))
    except ValueError:
        return None


def to_count(text):
    match = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*([KkMm])?\b", str(text))
    if not match:
        return None
    try:
        number = float(match.group(1).replace(",", ""))
    except ValueError:
        return None
    multiplier = {"k": 1_000, "m": 1_000_000}.get((match.group(2) or "").lower(), 1)
    return int(round(number * multiplier))


def select_text(card, selectors):
    for selector in selectors:
        element = card.select_one(selector)
        if element:
            value = clean_text(element.get_text(" ", strip=True))
            if value:
                return value
    return ""


def get_lines(card):
    lines = [clean_text(line) for line in card.get_text("\n", strip=True).split("\n")]
    return [line for line in lines if line]


def match_known_brand(text):
    if not text:
        return None
    low = text.lower().strip()

    for alias, canon in ALIAS_TO_BRAND.items():
        if re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", low):
            return canon

    tokens = re.findall(r"[a-z0-9\-]+", low)
    if tokens:
        first = tokens[0]
        if first not in GENERIC_WORDS and len(first) >= 4:
            close = get_close_matches(first, [b.lower() for b in ALL_KNOWN_BRANDS], n=1, cutoff=0.82)
            if close:
                return ALIAS_TO_BRAND.get(close[0], close[0].title())

    return None


def extract_brand_dynamic(card, cfg, product_name):
    raw_dom = select_text(card, cfg.get("brand", []))
    if raw_dom and 2 <= len(raw_dom) <= 35:
        cleaned = re.sub(r"^(?:Brand|Visit the|Store)\s*[:\-]?\s*", "", raw_dom, flags=re.I).strip()
        known = match_known_brand(cleaned)
        if known:
            return known
        first_w = cleaned.split()[0].lower() if cleaned.split() else ""
        if cleaned and first_w not in GENERIC_WORDS:
            if cleaned.islower() or (cleaned.isupper() and len(cleaned) > 4):
                return cleaned.title()
            return cleaned

    known_in_name = match_known_brand(product_name)
    if known_in_name:
        return known_in_name

    if not product_name:
        return "Unknown"

    delim_match = re.match(r"^([A-Za-z0-9&'.\-]{2,20})\s*(?:\|| - | – | : )", product_name)
    if delim_match:
        cand = delim_match.group(1).strip()
        if cand.lower() not in GENERIC_WORDS:
            return cand

    words = product_name.split()
    if words:
        first_clean = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9&'.-]+$", "", words[0])
        if (
            len(first_clean) >= 2
            and first_clean.lower() not in GENERIC_WORDS
            and not re.match(r"^\d+(?:ml|l|g|kg|cm|mm|inch|gb|tb|w|v|pc|pcs)?$", first_clean, re.I)
            and (first_clean[0].isupper() or first_clean.isupper())
        ):
            if len(words) > 1 and first_clean.lower() in {"allen", "u.s.", "us", "boat", "fire"}:
                second_clean = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9&'.-]+$", "", words[1])
                if second_clean and second_clean.lower() not in GENERIC_WORDS:
                    return f"{first_clean} {second_clean}"
            return first_clean

    return "Unknown"


def get_link_and_id(card, site, cfg):
    anchors = []
    if card.name == "a" and card.get("href"):
        anchors.append(card)
    anchors.extend(card.select("a[href]"))

    for anchor in anchors:
        href = anchor.get("href", "")
        candidates = [href] + parse_qs(urlparse(href).query).get("url", [])

        for candidate in candidates:
            match = re.search(cfg["link_regex"], candidate, re.IGNORECASE)
            if match:
                product_id = match.group(1)
                if site == "Amazon":
                    product_id = product_id.upper()
                    return f"{cfg['base']}/dp/{product_id}", product_id
                return urljoin(cfg["base"], candidate.split("?")[0]), product_id

    return None, None


def get_name(card, cfg, lines, brand=""):
    def ok(text):
        return len(text) >= 8 and text.lower() != brand.lower()

    name = select_text(card, cfg["name"])
    if ok(name):
        if brand and brand != "Unknown" and brand.lower() not in name.lower():
            return f"{brand} {name}"
        return name

    h2 = card.select_one("h2[aria-label]")
    if h2 and ok(clean_text(h2["aria-label"])):
        return clean_text(h2["aria-label"])

    titles = [clean_text(tag.get("title", "")) for tag in [card] + card.select("[title]")]
    titles = [t for t in titles if ok(t)]
    if titles:
        best_title = max(titles, key=len)
        if brand and brand != "Unknown" and brand.lower() not in best_title.lower():
            return f"{brand} {best_title}"
        return best_title

    alts = [clean_text(img.get("alt", "")) for img in card.select("img[alt]")]
    alts = [a for a in alts if ok(a)]
    if alts:
        return max(alts, key=len)

    skip_words = ("₹", " off", "ratings", "reviews", "delivery", "bought", "sponsored", "size", "free")
    candidates = [l for l in lines if ok(l) and not any(w in l.lower() for w in skip_words)]
    return max(candidates, key=len) if candidates else ""


def get_prices(card, cfg, text):
    price = to_float(select_text(card, cfg["price"]))
    mrp = to_float(select_text(card, cfg["mrp"]))

    if mrp is None:
        strike_text = select_text(card, ["s", "del", "[style*='line-through']"])
        mrp = to_float(strike_text)

    amounts = []
    for match in re.finditer(r"(?<!save\s)(?<!off\s)₹\s?(\d[\d,]*(?:\.\d+)?)", text, re.IGNORECASE):
        val = to_float(match.group(1))
        if val and val > 0:
            amounts.append(val)

    if price is None and amounts:
        price = amounts[0]

    if mrp is None and price is not None:
        bigger = [a for a in amounts if a > price]
        if bigger:
            mrp = bigger[0]

    if price is not None and mrp is not None and mrp <= price:
        mrp = None

    return price, mrp


def get_discount(card, cfg, text, price, mrp):
    def valid(value):
        return value is not None and 0 < value < 100

    value = to_float(select_text(card, cfg["discount"]))
    if valid(value):
        return value

    match = re.search(r"(\d{1,2})\s?%\s*off", text, re.IGNORECASE)
    if match and valid(float(match.group(1))):
        return float(match.group(1))

    if price and mrp and mrp > price:
        value = round((mrp - price) / mrp * 100, 1)
        if valid(value):
            return value

    return None


def get_rating(card, cfg, lines, text):
    def valid(value):
        return value is not None and 1 <= value <= 5

    value = to_float(select_text(card, cfg["rating"]))
    if valid(value):
        return value

    match = re.search(r"(\d(?:\.\d)?)\s*out of 5", text)
    if match and valid(float(match.group(1))):
        return float(match.group(1))

    for line in lines:
        match = re.fullmatch(r"([1-5]\.\d)\s*★?", line)
        if match:
            return float(match.group(1))

    return None


def get_ratings_count(card, cfg, text):
    raw = select_text(card, cfg["ratings_count"])
    if raw:
        count = to_count(raw)
        if count:
            return count

    patterns = (
        r"(\d[\d,]*(?:\.\d+)?[KkMm]?)\s+(?:global\s+)?ratings?\b",
        r"(\d[\d,]*(?:\.\d+)?[KkMm]?)\s+reviews?\b",
        r"\(\s*(\d[\d,]*(?:\.\d+)?[KkMm]?)\s*\)",
    )
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            count = to_count(match.group(1))
            if count:
                return count

    return None


def is_relevant(product_name, brand, terms):
    stop_terms = {"wear", "items", "products", "for", "and", "in", "under", "best"}
    meaningful_terms = [t for t in terms if t not in stop_terms]
    if not meaningful_terms:
        return True
    combined = f"{product_name} {brand}".lower()
    return any(term in combined for term in meaningful_terms)


def parse_card(card, site, cfg):
    link, product_id = get_link_and_id(card, site, cfg)
    if not product_id:
        return None

    lines = get_lines(card)
    text = " ".join(lines)

    html_brand = select_text(card, cfg.get("brand", []))
    raw_name = get_name(card, cfg, lines, brand=html_brand)
    if not raw_name:
        return None

    h2 = card.select_one("h2[aria-label]")
    aria_label = clean_text(h2["aria-label"]) if h2 else ""

    sponsored = (
        bool(re.match(r"\s*sponsored", raw_name, re.IGNORECASE))
        or bool(re.match(r"\s*sponsored", aria_label, re.IGNORECASE))
        or any(line.lower() in ("sponsored", "ad") for line in lines)
    )
    name = re.sub(r"^\s*Sponsored(?:\s+Ad)?\s*[-–:]?\s*", "", raw_name, flags=re.IGNORECASE)
    name = clean_text(name)

    brand = extract_brand_dynamic(card, cfg, name)
    price, mrp = get_prices(card, cfg, text)

    return {
        "brand": brand,
        "product_name": name,
        "price": price,
        "mrp": mrp,
        "discount_pct": get_discount(card, cfg, text, price, mrp),
        "rating": get_rating(card, cfg, lines, text),
        "ratings_count": get_ratings_count(card, cfg, text),
        "sponsored": sponsored,
        "product_id": product_id,
        "product_link": link,
    }


def cards_from_selector(soup, cfg):
    return soup.select(cfg["card"]) if cfg.get("card") else []


def cards_from_links(soup, cfg):
    cards, seen = [], set()

    for anchor in soup.select(cfg["link_css"]):
        node = anchor
        for _ in range(6):
            if node is None or "₹" in node.get_text():
                break
            node = node.parent

        if node is not None and "₹" in node.get_text() and id(node) not in seen:
            seen.add(id(node))
            cards.append(node)

    return cards


def extract_products(cards, site, cfg, search, terms, scraped_at, page_no, seen_ids, start_pos=0):
    products = []

    for card in cards:
        item = parse_card(card, site, cfg)
        if not item:
            continue

        key = (site, item["product_id"])
        if key in seen_ids:
            continue
        seen_ids.add(key)

        item.update({
            "scraped_at": scraped_at,
            "search_keyword": search,
            "website": site,
            "page": page_no,
            "position": start_pos + len(products) + 1,
            "matches_search": is_relevant(item["product_name"], item["brand"], terms),
        })
        products.append(item)

    return products
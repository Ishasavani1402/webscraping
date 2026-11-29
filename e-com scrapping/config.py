OUTPUT_FILE = "e_com_products.csv"
DEBUG_DIR = "debug_html"
MAX_SCROLLS = 8
KEEP_ONLY_RELEVANT = False
DROP_ROWS_WITHOUT_PRICE = True

COLUMNS = [
    "scraped_at", "search_keyword", "website", "page", "position",
    "brand", "product_name", "price", "mrp", "discount_pct",
    "rating", "ratings_count", "sponsored", "matches_search",
    "product_id", "product_link",
]

SITES = {
    "Amazon": {
        "base": "https://www.amazon.in",
        "search_url": "https://www.amazon.in/s?k={q}&page={p}",
        "paginate": True,
        "wait_for": "div[data-component-type='s-search-result']",
        "card": "div[data-component-type='s-search-result']",
        "link_css": "a[href*='/dp/']",
        "link_regex": r"/(?:dp|gp/product)/([A-Z0-9]{10})",
        "brand": [
            "h2.a-size-mini span.a-size-base-plus",
            "div.a-row.a-size-base.a-color-secondary span.a-size-base-plus",
            "span.a-size-base-plus.a-color-base",
        ],
        "name": [
            "h2 a span",
            "h2 span.a-text-normal",
            "h2 span",
        ],
        "price": [".a-price:not(.a-text-price) .a-offscreen"],
        "mrp": [".a-price.a-text-price .a-offscreen"],
        "discount": [".savingsPercentage", "span.a-letter-space + span"],
        "rating": ["span.a-icon-alt"],
        "ratings_count": ["span.s-underline-text", "a[href*='#customerReviews'] span"],
    },
    "Flipkart": {
        "base": "https://www.flipkart.com",
        "search_url": "https://www.flipkart.com/search?q={q}&page={p}",
        "paginate": True,
        "wait_for": "div[data-id]",
        "card": "div[data-id]",
        "link_css": "a[href*='/p/']",
        "link_regex": r"/p/([A-Za-z0-9]+)",
        "brand": [".syl9yP", "div[class*='brand']", "span[class*='brand']"],
        "name": [".KzDlHz", ".WKTcLC", ".wjcEIp", "a[title]"],
        "price": [".Nx9bqj"],
        "mrp": [".yRaY8j"],
        "discount": [".UkUFwK"],
        "rating": [".XQDdHH"],
        "ratings_count": [".Wphh3N"],
    },
    "Meesho": {
        "base": "https://www.meesho.com",
        "search_url": "https://www.meesho.com/search?q={q}",
        "paginate": False,
        "wait_for": "a[href*='/p/']",
        "card": None,
        "link_css": "a[href*='/p/']",
        "link_regex": r"/p/([A-Za-z0-9]+)",
        "brand": [],
        "name": ["p[class*='ProductName']", "p[class*='productName']", "p[class*='Title']"],
        "price": ["h5"],
        "mrp": ["p[class*='Strike']", "span[class*='Strike']", "s"],
        "discount": ["span[class*='discount']", "span[class*='Discount']"],
        "rating": ["span[class*='rating']", "span[class*='Rating']"],
        "ratings_count": ["span[class*='Review']", "span[class*='RatingCount']"],
    },
}

BRAND_ALIASES = {
    "Realme": ["realme"],
    "Vivo": ["vivo"],
    "Crocs": ["crocs", "crocks"],
    "HP": ["hp", "hewlett-packard", "hewlett packard"],
    "Dell": ["dell", "alienware"],
    "Lenovo": ["lenovo"],
    "ASUS": ["asus"],
    "Acer": ["acer"],
    "Apple": ["apple", "macbook", "iphone", "ipad"],
    "Samsung": ["samsung", "galaxy"],
    "OnePlus": ["oneplus", "one plus"],
    "Redmi": ["redmi", "mi"],
    "Boat": ["boat", "boAt"],
    "Noise": ["noise"],
    "Fire-Boltt": ["fire-boltt", "fire boltt", "fireboltt"],
    "Nike": ["nike"],
    "Adidas": ["adidas"],
    "Puma": ["puma"],
    "Biba": ["biba"],
    "Allen Solly": ["allen solly"],
    "Prestige": ["prestige"],
    "Milton": ["milton"],
    "Hawkins": ["hawkins"],
}

ALIAS_TO_BRAND = {
    alias.lower(): canon
    for canon, aliases in BRAND_ALIASES.items()
    for alias in aliases
}
ALL_KNOWN_BRANDS = list(BRAND_ALIASES.keys())

GENERIC_WORDS = {
    "men", "mens", "men's", "women", "womens", "women's", "kids", "boys", "girls",
    "unisex", "baby", "set", "pack", "combo", "pair", "new", "latest", "stylish",
    "premium", "cotton", "silk", "wooden", "steel", "stainless", "plastic",
    "non", "stick", "electric", "portable", "wireless", "smart", "digital",
    "printed", "solid", "casual", "formal", "ethnic", "party", "winter", "summer",
    "pure", "organic", "natural", "heavy", "lightweight", "multicolor", "black",
    "white", "blue", "red", "green", "pink", "yellow", "grey", "brown", "the", "a",
    "hoodie", "hoodies", "hoodoe", "tshirt", "t-shirt", "shirt", "shirts",
    "jeans", "kurti", "kurtis", "shoes", "sandals", "slippers", "watch", "watches",
    "laptop", "laptops", "charger", "cable", "cover", "case", "bottle", "bottles",
}
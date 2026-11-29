from bs4 import BeautifulSoup
import requests
import pandas as pd
import glob
import re
import time
import random
from urllib.parse import urlparse, parse_qs


# ------------------ 1. SETTINGS ------------------

AMAZON_BASE = "https://www.amazon.in"


headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "en-IN,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Referer": "https://www.amazon.in/",
}
session = requests.Session()
session.headers.update(headers)


# ------------------ 2. BRAND IDENTIFICATION ------------------

brands = {
    "HP": ["HP", "Hewlett Packard"],
    "Dell": ["Dell"],
    "Lenovo": ["Lenovo"],
    "Apple": ["Apple"],
    "ASUS": ["ASUS"],
    "Acer": ["Acer"],
    "MSI": ["MSI"],
    "Samsung": ["Samsung"],
    "Microsoft": ["Microsoft"],
    "LG": ["LG"],
    "Infinix": ["Infinix"],
    "Xiaomi": ["Xiaomi", "Redmi"],
    "Chuwi": ["Chuwi"] , 
    "Primebook": ["Primebook"]
}


def get_brand(product_name):

    for brand, aliases in brands.items():

        for alias in aliases:

            pattern = r"^" + re.escape(alias) + r"(?=\s|$)"

            if re.search(pattern, product_name, re.IGNORECASE):
                return brand

    return "Unknown"


# ------------------ 3. EXTRACT PRODUCT URL ------------------

def get_product_url(product):

    links = product.find_all("a", href=True)

    for link in links:

        href = link.get("href")

        candidates = [href]

        # Extract sponsored redirect URL
        parsed_url = urlparse(href)

        query_params = parse_qs(parsed_url.query)

        if "url" in query_params:
            candidates.extend(query_params["url"])

        for candidate in candidates:

            match = re.search(
                r"/(?:dp|gp/product)/([A-Z0-9]{10})",
                candidate,
                re.IGNORECASE
            )

            if match:

                asin = match.group(1)

                return f"{AMAZON_BASE}/dp/{asin}"

    return " "


# ------------------ 4. EXTRACT SPECIFICATIONS ------------------

def extract_specifications(soup):

    specifications = {}

    # Specification tables
    for row in soup.select("tr"):

        heading = row.find("th")
        value = row.find("td")

        if heading and value:

            key = heading.get_text(" ", strip=True)
            val = value.get_text(" ", strip=True)

            specifications[clean(key).lower().rstrip(":")] = clean(val)

    # Detail bullets
    for item in soup.select(
        "#detailBullets_feature_div li"
    ):

        text = item.get_text(" ", strip=True)

        if ":" in text:

            key, value = text.split(":", 1)

            specifications[key.lower().strip()] = value.strip()

    # Product overview
    for row in soup.select(
        "#productOverview_feature_div tr"
    ):

        cells = row.find_all(["td", "th"])

        if len(cells) >= 2:

            key = cells[0].get_text(" ", strip=True)
            value = cells[-1].get_text(" ", strip=True)

            specifications[key.lower()] = value

    return specifications

def clean(text):
    return re.sub(r"[\u200e\u200f\u200b]", "", text).strip()

def get_specification(specifications, labels):
    # Exact label match first, then partial match
    for label in labels:
        for key, value in specifications.items():
            if clean(key) == label:
                return clean(value)
    for label in labels:
        for key, value in specifications.items():
            if label in clean(key):
                return clean(value)
    return " "


def is_blocked(response):
    text = response.text.lower()
    return (
        response.status_code == 503
        or "enter the characters you see below" in text
        or "validatecaptcha" in text
        or "productTitle" not in response.text   # real product pages always have this
    )


def fetch_product_page(url, max_tries=4):
    for attempt in range(1, max_tries + 1):
        try:
            response = session.get(url, timeout=20)
            if not is_blocked(response):
                return response
            print(f"  Blocked (try {attempt}/{max_tries}), waiting...")
        except requests.RequestException as e:
            print(f"  Request error (try {attempt}/{max_tries}):", e)
        time.sleep(random.uniform(5, 10) * attempt)
    return None
# ------------------ 5. READ HTML FILES ------------------

html_files = sorted(glob.glob("amazon_*.html"))

product_data = []

seen_urls = set()

total_cards = 0
valid_urls = 0


for html_file in html_files:

    print("\nReading:", html_file)

    with open(html_file, "r", encoding="utf-8") as file:

        soup = BeautifulSoup(file, "html.parser")

    products = soup.select(
        'div[data-cy="asin-faceout-container"]'
    )

    print("Products found:", len(products))

    total_cards += len(products)

    for product in products:

        # Product Name
        try:

            heading = product.find("h2")

            product_name = heading.get("aria-label").strip()

            product_name = re.sub(
                r"^Sponsored Ad\s*-\s*",
                "",
                product_name,
                flags=re.IGNORECASE
            )

        except:

            product_name = " "


        # Brand
        brand = get_brand(product_name)


        # Product Price
        try:

            product_price = product.find(
                "span",
                class_="a-price-whole"
            ).get_text(strip=True)

        except:

            product_price = " "


        # Reviews
        try:

            review = product.find(
                "span",
                attrs={"aria-hidden": "true"},
                class_="a-size-small a-color-base"
            ).get_text(strip=True)

        except:

            review = " "


        # Product URL - UPDATED
        product_url = get_product_url(product)

        if product_url == " ":

            print("Product URL not found:", product_name)
            continue

        if product_url in seen_urls:
            continue

        seen_urls.add(product_url)

        valid_urls += 1


        # ------------------ 6. PRODUCT DETAILS ------------------

        print("\nExtracting:", product_name)

        model_name = " "
        screen_size = " "
        status = "ok"

        response = fetch_product_page(product_url)

        if response is None:
            status = "blocked"
        else:
            try:
                detail_soup = BeautifulSoup(response.text, "html.parser")
                specifications = extract_specifications(detail_soup)

                model_name = get_specification(
                    specifications,
                    ["model name", "series", "item model number", "model number"]
                )
                screen_size = get_specification(
                    specifications,
                    ["standing screen display size", "screen size", "display size"]
                )
            except Exception as e:
                status = "parse_error"
                print("Extraction Error:", e)

        # Fallback is OUTSIDE the try, so it always runs
        if model_name.strip() == "":
            model_name = " ".join(product_name.split()[:4])

        print("Model Name:", model_name, "| Screen:", screen_size, "| Status:", status)


        # Store product information
        product_data.append({

            "brand": brand,
            "product_name": product_name,
            "product_price": product_price,
            "reviews": review,
            "model_name": model_name,
            "screen_size": screen_size,
            "product_url": product_url , 
            "status": status

        })

        # Wait before next request
        time.sleep(2)


# ------------------ 7. SAVE CSV ------------------

columns = [
    "brand",
    "product_name",
    "product_price",
    "reviews",
    "model_name",
    "screen_size",
    "product_url" , 
    "status"
]

df = pd.DataFrame(product_data, columns=columns)

if not df.empty:

    df.to_csv(
        "amazon_detailed_products.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nBrand-wise Product Count:")
    print(df["brand"].value_counts())

else:

    print("\nNo product details extracted!")


# ------------------ 8. FINAL SUMMARY ------------------

print("\n========== SCRAPING SUMMARY ==========")

print("Total HTML Pages:", len(html_files))
print("Total Product Cards:", total_cards)
print("Valid Product URLs:", valid_urls)
print("Unique Products:", len(df))

print("\nCSV process completed!")

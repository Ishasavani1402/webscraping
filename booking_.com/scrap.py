import re
import csv
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from urllib.parse import quote_plus
from datetime import datetime

def text_of(element):
    return element.get_text(" ", strip=True) if element else ""

print("Hello! Welcome to the Booking.com scraper.")

city = input("Enter city (example: Indore): ").strip()
checkin = input("Check-in date (YYYY-MM-DD): ").strip()
checkout = input("Check-out date (YYYY-MM-DD): ").strip()
adults = input("Number of adults (default 2): ").strip() or "2"

try:
    ci = datetime.strptime(checkin, "%Y-%m-%d")
    co = datetime.strptime(checkout, "%Y-%m-%d")
    if co <= ci:
        raise ValueError
except ValueError:
    print("Invalid dates. Use YYYY-MM-DD and make sure checkout is after check-in.")
    exit()
URL = (
    f"https://www.booking.com/searchresults.html?ss={quote_plus(city)}"
    f"&checkin={checkin}&checkout={checkout}"
    f"&group_adults={adults}&no_rooms=1&group_children=0&lang=en-us"
)

OUTPUT_FILE = f"{city.lower().replace(' ', '_')}_hotels.csv"
print("Starting scraping...")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)   # visible browser is blocked less often
    page = browser.new_page()
    page.goto(URL, timeout=60000)

    # Wait until hotel cards appear
    page.wait_for_selector('[data-testid="property-card"]', timeout=30000)

    # Scroll to load more hotels
    # Keep loading until no new hotels appear
    previous_count = 0
    same_count_times = 0

    while same_count_times < 3:   # stop after 3 rounds with no new hotels
        page.mouse.wheel(0, 5000)
        page.wait_for_timeout(2500)

        # Click "Load more results" if the button is there
        load_more = page.locator('button:has-text("Load more results")')
        if load_more.count() > 0:
            try:
                load_more.first.click()
                page.wait_for_timeout(3000)
            except Exception:
                pass

        current_count = page.locator('[data-testid="property-card"]').count()
        print("Hotels loaded so far:", current_count)

        if current_count == previous_count:
            same_count_times += 1
        else:
            same_count_times = 0
            previous_count = current_count

        if current_count >= 100:   # safety limit, change as you like
            break

    html = page.content()
    browser.close()

soup = BeautifulSoup(html, "lxml")
cards = soup.select('div[data-testid="property-card"]')
print("Hotels found:", len(cards))

hotels = []

for card in cards:
    name = text_of(card.select_one('div[data-testid="title"]'))
    location = text_of(card.select_one('span[data-testid="address-link"]'))
    price = text_of(card.select_one('span[data-testid="price-and-discounted-price"]'))

    review_text = text_of(card.select_one('div[data-testid="review-score"]'))
    rating_match = re.search(r"\d+\.\d+", review_text)
    reviews_match = re.search(r"([\d,]+)\s+reviews?", review_text)

    link_tag = card.select_one('a[data-testid="title-link"]')
    link = link_tag["href"].split("?")[0] if link_tag else ""

    hotels.append({
        "hotel_name": name,
        "price": price,
        "location": location,
        "rating": rating_match.group() if rating_match else "",
        "reviews": reviews_match.group(1) if reviews_match else "",
        "link": link,
    })

seen = set()
unique_hotels = []
for h in hotels:
    if h["link"] not in seen:
        seen.add(h["link"])
        unique_hotels.append(h)
hotels = unique_hotels


with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(
        f, fieldnames=["hotel_name", "price", "location", "rating", "reviews", "link"]
    )
    writer.writeheader()
    writer.writerows(hotels)

print(f"Saved {len(hotels)} hotels to {OUTPUT_FILE}")
import random
from datetime import datetime
from urllib.parse import quote_plus

import pandas as pd
from playwright.sync_api import sync_playwright

from browser import scrape_page
from config import COLUMNS, DROP_ROWS_WITHOUT_PRICE, KEEP_ONLY_RELEVANT, OUTPUT_FILE, SITES
from storage import normalize_brand_column, print_report, save_to_csv


def main():
    print("Hello! Welcome to the Dynamic E-commerce Scraper (Amazon, Flipkart, Meesho).")

    search = input("Enter product/category to search (e.g., laptops, women wear, kitchen): ").strip()
    if not search:
        print("Search text is empty. Exiting.")
        return

    pages_input = input("Pages to scrape per site (default 2): ").strip()
    pages = int(pages_input) if pages_input.isdigit() and int(pages_input) > 0 else 2

    terms = search.lower().split()
    scraped_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows, seen_ids = [], set()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            locale="en-IN",
            timezone_id="Asia/Kolkata",
        )
        page = context.new_page()

        for site, cfg in SITES.items():
            print(f"\n=== {site} ===")

            for page_no in range(1, pages + 1):
                if page_no > 1 and not cfg["paginate"]:
                    break

                url = cfg["search_url"].format(q=quote_plus(search), p=page_no)
                print(f"Page {page_no}: {url}")

                try:
                    products = scrape_page(
                        page, site, cfg, url, page_no, search, terms, scraped_at, seen_ids
                    )
                except Exception as error:
                    print(f"  Error on {site} page {page_no}: {error}")
                    products = []

                rows.extend(products)

                if not products:
                    break

                page.wait_for_timeout(random.randint(3000, 6000))

        browser.close()

    if not rows:
        print("\nNo products scraped. Check the saved pages in the debug_html folder.")
        return

    df = pd.DataFrame(rows, columns=COLUMNS)
    df = normalize_brand_column(df, "brand")

    if DROP_ROWS_WITHOUT_PRICE:
        before = len(df)
        df = df[df["price"].notna()]
        print(f"\nRemoved {before - len(df)} rows without a price.")

    if KEEP_ONLY_RELEVANT:
        before = len(df)
        df = df[df["matches_search"]]
        print(f"Removed {before - len(df)} rows that do not match '{search}'.")

    if df.empty:
        print("No valid products left after cleaning.")
        return

    final = save_to_csv(df)

    print("\n================================")
    print("SCRAPING COMPLETED SUCCESSFULLY")
    print("================================")
    print("New products scraped :", len(df))
    print("Total products in CSV:", len(final))
    print("CSV saved            :", OUTPUT_FILE)

    print_report(df)

    print("\nSample rows:")
    print(df[["website", "brand", "product_name", "price", "rating"]].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
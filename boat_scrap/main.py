"""
boAt Product Scraper - entry point.

Setup (one time):
    pip install playwright beautifulsoup4 pandas
    playwright install chromium

Run:
    python main.py
"""

from config import CATEGORIES
from scrap import scrape_category
from storage import save_to_csv


def main():
    print("boAt Product Scraper")
    print("Available categories:", ", ".join(CATEGORIES))
    print("(You can also paste a full boat-lifestyle.com collection URL)\n")

    while True:
        user_input = input("Enter category (or 'q' to quit): ").strip()

        if user_input.lower() in {"q", "quit", "exit"}:
            break
        if not user_input:
            continue

        print(f"\nScraping '{user_input}' ...")
        rows = scrape_category(user_input)
        print(f"Total scraped: {len(rows)}")
        save_to_csv(rows)
        print()


if __name__ == "__main__":
    main()
"""
Browser part (Playwright): open pages, scroll, hand HTML to the parser.
"""

import re
import time

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

from config import HEADLESS, MAX_PAGES, PAGE_TIMEOUT_MS, SCROLL_PAUSE, USER_AGENT
from parser import parse_products
from utils import resolve_category_url


def scroll_to_bottom(page):
    """Scroll until page height stops growing (loads lazy products)."""
    last_height = 0
    for _ in range(25):
        page.mouse.wheel(0, 4000)
        time.sleep(SCROLL_PAUSE)
        height = page.evaluate("document.body.scrollHeight")
        if height == last_height:
            break
        last_height = height


def click_load_more(page):
    """Click 'Load more' style buttons if the page has them."""
    for label in ("Load More", "Show More", "View More"):
        try:
            button = page.get_by_role("button", name=re.compile(label, re.I)).first
            while button.is_visible(timeout=1000):
                button.click()
                time.sleep(SCROLL_PAUSE + 0.8)
        except Exception:
            pass


def scrape_category(category_input: str) -> list[dict]:
    """Scrape every page of one category and return a list of product dicts."""
    url, label = resolve_category_url(category_input)
    all_rows, seen_urls = [], set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context(
            user_agent=USER_AGENT, viewport={"width": 1366, "height": 900}
        )
        page = context.new_page()

        for page_no in range(1, MAX_PAGES + 1):
            page_url = f"{url}?page={page_no}"
            print(f"  -> Loading page {page_no}: {page_url}")

            try:
                page.goto(page_url, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT_MS)
                page.wait_for_selector('a[href*="/products/"]', timeout=20000)
            except PWTimeout:
                print("     No products found / page timed out. Stopping.")
                break

            scroll_to_bottom(page)
            click_load_more(page)

            rows = parse_products(page.content(), category_input, label)
            new_rows = [r for r in rows if r["product_url"] not in seen_urls]

            if not new_rows:
                print("     No new products. Last page reached.")
                break

            seen_urls.update(r["product_url"] for r in new_rows)
            all_rows.extend(new_rows)
            print(f"     Found {len(new_rows)} new products")

        browser.close()

    return all_rows
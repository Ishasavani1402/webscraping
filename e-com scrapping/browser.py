import os
import random
from bs4 import BeautifulSoup

from config import DEBUG_DIR, MAX_SCROLLS
from parser import cards_from_selector, cards_from_links, extract_products


def scroll_page(page):
    last_height = 0
    for _ in range(MAX_SCROLLS):
        page.mouse.wheel(0, 4000)
        page.wait_for_timeout(random.randint(1200, 2000))
        height = page.evaluate("document.body.scrollHeight")
        if height == last_height:
            break
        last_height = height


def looks_blocked(html):
    html = html.lower()
    signs = [
        "enter the characters you see below", "validatecaptcha",
        "access denied", "are you a robot", "unusual traffic",
    ]
    return any(sign in html for sign in signs)


def save_debug_html(html, site, page_no):
    os.makedirs(DEBUG_DIR, exist_ok=True)
    path = os.path.join(DEBUG_DIR, f"{site.lower()}_page{page_no}.html")
    with open(path, "w", encoding="utf-8") as file:
        file.write(html)
    return path


def scrape_page(page, site, cfg, url, page_no, search, terms, scraped_at, seen_ids):
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.keyboard.press("Escape")

    try:
        page.wait_for_selector(cfg["wait_for"], timeout=20000)
    except Exception:
        print("  Warning: product elements did not appear (page slow or blocked).")

    scroll_page(page)
    html = page.content()

    if looks_blocked(html):
        print("  Warning: the site is showing a robot-check / blocked page.")

    soup = BeautifulSoup(html, "html.parser")

    cards = cards_from_selector(soup, cfg)
    products = extract_products(cards, site, cfg, search, terms, scraped_at, page_no, seen_ids)
    method = "card selector"

    if len(products) < 5:
        link_cards = cards_from_links(soup, cfg)
        extra = extract_products(
            link_cards, site, cfg, search, terms, scraped_at, page_no, seen_ids,
            start_pos=len(products),
        )
        if extra:
            products += extra
            cards = link_cards if not cards else cards
            method = "product links" if method == "card selector" and len(extra) == len(products) else "both"

    print(f"  Cards found: {len(cards)} | Products extracted: {len(products)} (method: {method})")

    if not products:
        path = save_debug_html(html, site, page_no)
        print(f"  0 products extracted. Page saved to: {path}")

    return products
# E-Commerce Product Scraping & Analysis (Amazon, Flipkart, Meesho)

An end-to-end data project: scrape product listings from **Amazon.in, Flipkart and Meesho** for any search keyword, clean them into one analysis-ready dataset, and explore prices, discounts, ratings and brands in an interactive **Power BI dashboard**.

![Dashboard](powerBi/e-com_analysis.png)

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [How It Works](#how-it-works)
6. [Dataset](#dataset)
7. [Power BI Dashboard](#power-bi-dashboard)
8. [Key Insights](#key-insights)
9. [How to Run](#how-to-run)
10. [Known Limitations](#known-limitations)
11. [Future Improvements](#future-improvements)
12. [Author](#author)

---

## Project Overview

Shoppers compare the same product on several websites before buying: one site shows a bigger discount, another a lower price. Doing this by hand takes a long time.

This project automates it:
- The user types **any** keyword (for example `airpods`, `crocs`, `bedsheets`).
- The scraper opens all three websites, collects the product cards and saves them in **one CSV with the same columns for every site**.
- The CSV is loaded into Power BI to compare the websites on price, discount, rating, brand and price range.

## Key Features

- **One scraper, three websites**: site-specific selectors live in `config.py`, so adding a new site means adding a config block.
- **Works for any keyword**: no hard-coded product category.
- **User input at run time**: search text and number of pages.
- **Handles lazy loading**: scrolls the page until no new products load.
- **Resilient parsing**: falls back to product links, text patterns and regex when a site's CSS class names change.
- **Clean, DA-ready output**: numeric `price`, `mrp`, `discount_pct`, `rating`, `ratings_count`, plus a `product_id` for each product.
- **Brand cleaning**: brand is read from the card, matched against a known-brand alias list, and generic words (such as "men", "wireless") are removed.
- **Append mode with de-duplication**: each run adds new rows to the same CSV. The same product on the same site, keyword and day is stored only once.
- **Debug HTML dump**: saves the page when scraping fails, so selectors are easy to fix.

## Tech Stack

| Area | Tools |
|---|---|
| Scraping | Python, Playwright (Chromium), BeautifulSoup |
| Cleaning | pandas, regex |
| Storage | CSV (UTF-8) |
| Visualization | Power BI, DAX |

## Project Structure

```
e-com scrapping/
├── main.py              # Entry point: asks for input, runs all sites, cleans and saves
├── config.py            # Site settings, selectors, column list, brand aliases
├── browser.py           # Playwright: open page, scroll, block detection, debug HTML
├── parser.py            # Extract name, brand, price, MRP, discount, rating, link
├── storage.py           # Brand cleaning, CSV append + de-duplication, quality report
├── e_com_products.csv   # Final scraped dataset
├── debug_html/          # Saved pages for debugging selectors
└── powerBi/
    ├── e-com_analysis.pbix   # Power BI report
    └── e-com_analysis.png    # Dashboard screenshot
```

## How It Works

```
User keyword  →  Playwright opens site  →  Scroll to load all products
      →  BeautifulSoup parses each product card  →  Clean price / discount / rating / brand
      →  Remove duplicates and rows without a price  →  Append to e_com_products.csv
      →  Power BI dashboard
```

1. **Input**: `main.py` asks for a keyword and the number of pages per site.
2. **Scrape**: `browser.py` opens each site, waits for products, scrolls, and returns the page HTML. Pages that look blocked (captcha) are reported.
3. **Parse**: `parser.py` turns each product card into a row (name, brand, price, MRP, discount, rating, ratings count, link, product ID).
4. **Clean**: `storage.py` standardises brands, converts text such as `₹1,299` or `9.3K` into numbers and drops rows without a price.
5. **Save**: new rows are appended to `e_com_products.csv`. A report prints the missing values per website.
6. **Analyse**: the CSV is connected to Power BI.

## Dataset

**File:** `e_com_products.csv`: 590 products, 16 columns.

| Website | Products |
|---|---|
| Amazon | 239 |
| Flipkart | 239 |
| Meesho | 112 |

Search keywords used: `airpods`, `bedsheets`, `crocs`.

| Column | Description |
|---|---|
| scraped_at | Date and time of scraping |
| search_keyword | Keyword typed by the user |
| website | Amazon / Flipkart / Meesho |
| page, position | Page number and rank on the page |
| brand | Cleaned brand name (`Unknown` if not found) |
| product_name | Product title |
| price | Selling price (₹) |
| mrp | Original price (₹) |
| discount_pct | Discount percentage |
| rating | Star rating (out of 5) |
| ratings_count | Number of ratings |
| sponsored | Whether the listing is an ad |
| matches_search | Whether the title contains the search words |
| product_id | Unique ID from the product link |
| product_link | Product URL |

## Power BI Dashboard

**File:** `powerBi/e-com_analysis.pbix`

**Slicers:** Products (keyword), Website, Brand

**KPI cards:** Avg Discount %, Avg Price, Total Products, Total Ratings

**Visuals:**
- Total Products by Price Range and Website
- Avg Price by Website
- Avg Discount % by Website
- Top 10 Brands by Number of Products
- Top 10 Brands by Discount %
- Total Products and Unique Brands by Website

**Custom DAX measures** (display folder `KPIs`):

| Measure | Purpose |
|---|---|
| Total Products | Distinct count of `product_id` |
| Avg Price | Average selling price |
| Avg Discount % | Average of each product's discount, using MRP and price |
| Total Discount % | Overall discount on the total MRP vs. total price |
| Avg Rating | Average star rating |
| Total Ratings | Sum of `ratings_count` |
| Unique Brands | Distinct brands, `Unknown` excluded |
| Sponsored % | Share of sponsored listings |

**Calculated column:** `Price Range`: Budget (< ₹500), Mid (₹500–1,999), Premium (₹2,000–9,999), Luxury (₹10,000+). The limits are based on the data: median price is about ₹500.

## Key Insights

- **590 products** and about **3 million ratings** were analysed across 3 websites.
- Overall **average discount is about 56%**, and the **average price is about ₹2K**.
- **Flipkart gives the highest average discount (about 62%)**. Amazon has the highest average price (about ₹3.4K) because its results include higher-priced items such as premium earbuds.
- **Meesho is the cheapest** (average about ₹0.3K), and its products sit almost entirely in the Budget range.
- Most products fall in the **Budget range (under ₹500)**: 295 of 590.
- **Flipkart lists the most distinct brands (82)**, followed by Amazon (53). Crocs has the most listings of any brand.
- The overall discount on the whole basket (**Total Discount %**, about 44%) is lower than the average per-product discount (about 56%). Cheap items carry the big discounts, while expensive items are discounted less.

> Numbers come from the three keywords scraped on 29 Nov 2026. Prices and discounts change daily, so re-run the scraper for fresh data.

## How to Run

**1. Clone the repository**
```bash
git clone https://github.com/Ishasavani1402/<your-repo-name>.git
cd "<your-repo-name>/e-com scrapping"
```

**2. Install requirements** (Python 3.10+)
```bash
pip install playwright beautifulsoup4 pandas lxml
playwright install chromium
```

**3. Run the scraper**
```bash
python main.py
```
Enter a keyword (for example `crocs`) and the number of pages when asked. A Chrome window opens and scrapes Amazon, Flipkart and Meesho one after another. Do not close it. When it finishes, the data is added to `e_com_products.csv`.

**4. Open the dashboard**
- Open `powerBi/e-com_analysis.pbix` in **Power BI Desktop**.
- If asked for the data location, point it to your `e_com_products.csv` (Home → Transform data → Data source settings).
- Click **Refresh**.

## Known Limitations

- **Meesho has no brand on its listing pages.** Brand is guessed from the title, so Meesho brand values are not reliable. Some generic words (such as "Bluetooth") can appear as a brand.
- **About 31% of Flipkart products** and 14% of Amazon products have `Unknown` brand.
- The **`sponsored` flag is `False` for every row**, so ad detection does not work yet. Sponsored % is not used in the dashboard.
- **Meesho pages** load only one page of results (no pagination).
- Some products have no MRP, rating or ratings count (about 23–30%). These are stored as blank, not zero.
- Websites change their HTML often. If a column suddenly comes back empty, check `debug_html/` and update the selectors in `config.py`.
- Amazon may show a captcha when scraping too fast. Keep page counts small.
- This project is for **learning and portfolio use**. Check each site's terms of service before scraping at scale.

## Future Improvements

- Fix sponsored-ad detection.
- Better brand detection for Meesho and Flipkart.
- Price tracking over time (run daily, chart price changes).
- Load data into MySQL and connect Power BI to the database.
- Set price ranges per category instead of fixed limits.
- Add more websites (Myntra, Ajio).

## Author

**Isha**: aspiring Data Analyst (Python, SQL, Power BI)
GitHub: [@Ishasavani1402](https://github.com/Ishasavani1402)
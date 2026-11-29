import os
import pandas as pd

from config import COLUMNS, GENERIC_WORDS, OUTPUT_FILE
from parser import match_known_brand


def normalize_brand_column(df, col="brand"):
    def _clean(val):
        if not val or str(val).strip().lower() in {"", "unknown", "nan", "none"}:
            return "Unknown"
        s = str(val).strip()
        known = match_known_brand(s)
        if known:
            return known
        parts = s.split()
        while len(parts) > 1 and parts[-1].lower() in GENERIC_WORDS:
            parts.pop()
        cleaned = " ".join(parts).strip()
        if not cleaned or cleaned.lower() in GENERIC_WORDS:
            return "Unknown"
        return cleaned

    df[col] = df[col].apply(_clean)
    return df


def save_to_csv(df):
    final = df

    if os.path.exists(OUTPUT_FILE):
        try:
            old = pd.read_csv(OUTPUT_FILE, encoding="utf-8-sig", dtype={"product_id": str})
        except Exception:
            old = None

        if old is not None and set(COLUMNS).issubset(old.columns):
            final = pd.concat([old[COLUMNS], df], ignore_index=True)
        else:
            backup = "products_old_format.csv"
            os.replace(OUTPUT_FILE, backup)
            print(f"\nOld products.csv had a different format. Moved it to: {backup}")

    final["_day"] = final["scraped_at"].astype(str).str[:10]
    final = final.drop_duplicates(
        subset=["website", "product_id", "search_keyword", "_day"], keep="last"
    ).drop(columns="_day")

    final.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    return final


def print_report(df):
    print("\nProducts per website:")
    print(df["website"].value_counts().to_string())

    cols = ["price", "mrp", "discount_pct", "rating", "ratings_count"]
    missing = (df[cols].isna().groupby(df["website"]).mean() * 100).round(1)
    missing["brand_unknown"] = (
        (df["brand"] == "Unknown").groupby(df["website"]).mean() * 100
    ).round(1)

    print("\nMissing values per website (%):")
    print(missing.to_string())
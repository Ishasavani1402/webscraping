"""
CSV part: append new rows without overwriting old data.
Same product + same date is skipped, so rerunning on the same day is safe.
"""

import pandas as pd

from config import COLUMNS, OUTPUT_CSV


def save_to_csv(rows: list[dict]) -> None:
    if not rows:
        print("Nothing to save.")
        return

    new_df = pd.DataFrame(rows, columns=COLUMNS)

    # First run: create the file with header
    if not OUTPUT_CSV.exists():
        new_df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
        print(f"Created {OUTPUT_CSV} with {len(new_df)} rows")
        return

    # Later runs: drop rows already saved today, then append
    old_df = pd.read_csv(OUTPUT_CSV)
    saved = set(zip(old_df["product_url"], old_df["scraped_at"].astype(str).str[:10]))
    keep = [
        (url, ts[:10]) not in saved
        for url, ts in zip(new_df["product_url"], new_df["scraped_at"])
    ]
    new_df = new_df[keep]

    if new_df.empty:
        print("All products were already scraped today. Nothing new to append.")
        return

    new_df.to_csv(OUTPUT_CSV, mode="a", header=False, index=False, encoding="utf-8-sig")
    print(f"Appended {len(new_df)} rows -> {OUTPUT_CSV} (total: {len(old_df) + len(new_df)})")
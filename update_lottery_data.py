#!/usr/bin/env python3
import os
import json
import time
from datetime import datetime
from wa_megamillions_scraper_v2 import get_year_data

DATA_FILE = "wa_megamillions_cleaned.json"

# Simple delta updater: re-scrape current year and previous year, merge unique, rewrite

def load_existing():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    data.sort(key=lambda x: x["draw_date"])  # ensure chronological
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def unique_merge(existing, incoming):
    seen = set((d["draw_date"], tuple(sorted(d["numbers"])), d["mega_ball"]) for d in existing)
    out = existing[:]
    added = 0
    for d in incoming:
        key = (d["draw_date"], tuple(sorted(d["numbers"])), d["mega_ball"]) 
        if key not in seen:
            seen.add(key)
            out.append(d)
            added += 1
    return out, added


def main():
    existing = load_existing()
    now = datetime.utcnow()
    years = [now.year, now.year - 1]

    all_new = []
    for y in years:
        print(f"Fetching updates for {y}...")
        try:
            all_new.extend(get_year_data(y))
        except Exception as e:
            print("  Error fetching:", e)

    merged, added = unique_merge(existing, all_new)
    save_data(merged)
    print(f"Added {added} new draws. Total now {len(merged)}")

if __name__ == "__main__":
    main()


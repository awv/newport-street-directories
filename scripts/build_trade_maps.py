#!/usr/bin/env python3
"""
build_trade_maps.py
-------------------
Builds data/trade_maps.json for trade_map.html:
- Top 30 mapped individual occupations (excluding non-trades like Void)
- 7 major occupational sectors (Metal & Iron Workers, Maritime & Docks, Railway, etc.)
Each entry stores per-year totals and per-street year breakdowns for mapped streets.
"""

import csv
import json
import os
import sys
import time
from collections import Counter, defaultdict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR) if os.path.basename(SCRIPT_DIR) == "scripts" else SCRIPT_DIR
sys.path.insert(0, SCRIPT_DIR)

from build_trades_data import classify_family

DATA_CSV = os.path.join(PROJECT_ROOT, "data.csv")
STREETS_JSON = os.path.join(PROJECT_ROOT, "data", "streets.json")
OUTPUT_JSON = os.path.join(PROJECT_ROOT, "data", "trade_maps.json")

MAX_PUBLIC_YEAR = 1936

SECTORS = [
    "Metal & Iron Workers",
    "Maritime & Docks",
    "Railway",
    "Building & Construction",
    "Shopkeepers & Retail",
    "Clerical & Commercial",
    "Crafts & Artisans",
]

EXCLUDED_TRADES = {"void", "vacant", "empty", "shop", "(return)"}


def build():
    t0 = time.time()
    with open(STREETS_JSON, encoding="utf-8") as f:
        streets_list = json.load(f)

    streets_geo = {}
    for s in streets_list:
        if s.get("latitude") and s.get("longitude"):
            streets_geo[s["displayName"]] = {
                "s": s["displayName"],
                "slug": s["slug"],
                "lat": round(float(s["latitude"]), 6),
                "lng": round(float(s["longitude"]), 6),
            }

    # First pass: count mapped trades and collect sector/trade data
    trade_counts = Counter()
    rows_cached = []
    all_years_set = set()

    with open(DATA_CSV, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            yr = (r.get("year") or "").strip()
            if not yr.isdigit() or int(yr) > MAX_PUBLIC_YEAR:
                continue
            st = (r.get("street") or "").strip()
            tr = (r.get("trade") or "").strip()
            if not tr or st not in streets_geo:
                continue
            all_years_set.add(yr)
            rows_cached.append((yr, st, tr))
            if tr.lower() not in EXCLUDED_TRADES:
                trade_counts[tr] += 1

    top_trades = [tr for tr, _ in trade_counts.most_common(30)]
    top_trades_set = set(top_trades)

    # Aggregate by group key
    # key -> {"kind": "trade"|"sector", "totalsByYear": Counter, "streets": defaultdict(Counter)}
    groups = {}
    for tr in top_trades:
        groups[tr] = {"kind": "trade", "totalsByYear": Counter(), "streets": defaultdict(Counter)}
    for sec in SECTORS:
        groups[f"Sector: {sec}"] = {"kind": "sector", "totalsByYear": Counter(), "streets": defaultdict(Counter)}

    for yr, st, tr in rows_cached:
        if tr in top_trades_set:
            g = groups[tr]
            g["totalsByYear"][yr] += 1
            g["streets"][st][yr] += 1
        fam = classify_family(tr)
        sec_key = f"Sector: {fam}"
        if sec_key in groups:
            g = groups[sec_key]
            g["totalsByYear"][yr] += 1
            g["streets"][st][yr] += 1

    # Index only streets that appear in at least one group
    used_street_names = sorted({st for g in groups.values() for st in g["streets"].keys()})
    street_idx_map = {st: i for i, st in enumerate(used_street_names)}
    streets_out = [streets_geo[st] for st in used_street_names]

    groups_out = {}
    for key, g in groups.items():
        years = sorted(g["totalsByYear"].keys())
        st_map = {}
        for st, yr_counts in g["streets"].items():
            idx = str(street_idx_map[st])
            st_map[idx] = {
                "t": sum(yr_counts.values()),
                "y": dict(sorted(yr_counts.items())),
            }
        groups_out[key] = {
            "kind": g["kind"],
            "years": years,
            "totalsByYear": {y: g["totalsByYear"][y] for y in years},
            "totalAll": sum(g["totalsByYear"].values()),
            "streets": st_map,
        }

    out = {
        "order": top_trades + [f"Sector: {s}" for s in SECTORS],
        "streets": streets_out,
        "groups": groups_out,
    }
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)

    size_kb = os.path.getsize(OUTPUT_JSON) / 1024
    print(f"Wrote {OUTPUT_JSON} ({size_kb:.1f} KB) in {time.time() - t0:.2f}s:")
    print(f"  - {len(top_trades)} top trades + {len(SECTORS)} sectors")
    print(f"  - {len(streets_out)} mapped streets")


if __name__ == "__main__":
    build()

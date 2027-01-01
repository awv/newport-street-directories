#!/usr/bin/env python3
"""Audit data.csv (year <= 1936) for column-shifted trades:
1. House / villa / cottage names sitting in `trade`.
2. Surnames pushed into `trade` (when house names or forenames/initials sit in `surname`/`forename`).
"""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA_CSV = BASE / "data.csv"
REPORT_JSON = BASE / "scripts" / "shifted_trades_report.json"

FORENAME_TOKENS = {
    "mr", "mrs", "miss", "misses", "rev", "dr", "capt", "col", "maj", "gen", "sir",
    "john", "james", "william", "george", "henry", "thomas", "charles", "edward",
    "richard", "robert", "joseph", "samuel", "daniel", "david", "andrew", "alfred",
    "arthur", "albert", "frederick", "walter", "ernest", "frank", "harry", "edwin",
    "herbert", "benjamin", "stephen", "evan", "morgan", "rees", "moses", "jonas",
    "patrick", "alonzo", "fitzroy", "hugh", "elizabeth", "mary", "ann", "sarah",
    "jane", "margaret", "ellen", "hannah", "harriet", "alice", "emma", "louisa",
    "eliza", "clara", "emily", "charlotte", "catherine", "julia", "fanny", "cecilia",
    "hy", "wm", "thos", "chas", "geo", "jas", "saml", "edwd", "richd", "robt", "jos",
    "fredk", "jno", "benj", "jun", "junr", "sen", "senr", "senior", "junior", "wid", "widw",
}

HOUSE_HINT_RE = re.compile(
    r"(?:\b(?:villa|vil|v|cottage|cot|cottages|house|h|hou-e|lodge|bank|mount|grove|"
    r"crescent|terrace|place|hall|farm|inn|hotel|tavern|manor|abbey|hurst|croft|"
    r"field|brook|view|side|mead|wood|hill|rise|glen|holm|dene|mere|ford|well)\b\.?$|"
    r"^(?:st\.?\s+[A-Z]|the\s+[A-Z]|mon\.?\s+abri|olive\s+mount|sunny\s+bank|belle\s+isle))",
    re.I,
)

# Common occupational surnames that are usually real trades unless the row clearly has a forename/house shift
OCCUPATION_SURNAMES = {
    "baker", "smith", "mason", "butcher", "carpenter", "cooper", "tailor", "turner",
    "miller", "cook", "driver", "porter", "painter", "gardiner", "carter", "fowler",
    "fisher", "walker", "weaver", "brewer", "farmer", "clerk", "clark", "clarke",
    "taylor", "wright", "knight", "ward", "cole", "hall", "king", "green", "white",
    "black", "brown", "gray", "grey", "young", "king", "wood", "hill", "stone",
    "cross", "lane", "ford", "brooks", "wells", "marsh", "mead", "field", "fields",
    "page", "dyer", "glover", "chandler", "sadler", "saddler", "thatcher", "slater",
    "potter", "shepherd", "skinner", "tanner", "draper", "mercer", "packer", "piper",
    "wheeler", "chapman", "archer", "fletcher", "bowman", "forester", "parker",
    "spencer", "stewart", "butler", "steward", "bailiff", "marshal", "marshall",
    "judge", "priest", "bishop", "dean", "abbot", "abbott", "monk", "pope", "proctor",
}


def is_initial_or_forename(val: str) -> bool:
    v = val.strip()
    if not v:
        return False
    if re.match(r"^(?:[A-Z]\.?\s*){1,3}$", v):
        return True
    if re.match(r"^(?:Mrs?|Miss|Rev|Dr)\.?\s+", v, re.I):
        return True
    toks = [t.strip(".,").lower() for t in v.split() if t.strip(".,")]
    return bool(toks) and all(t in FORENAME_TOKENS or re.match(r"^[a-z]$", t) for t in toks)


def main():
    with open(DATA_CSV, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if (r.get("year") or "").isdigit() and int(r["year"]) <= 1936]

    surname_counts = Counter()
    house_counts = Counter()
    for r in rows:
        s = (r.get("surname") or "").strip()
        if re.match(r"^[A-Z][a-z'\-]+$", s):
            surname_counts[s.lower()] += 1
        b = (r.get("building_name") or "").strip()
        if b and len(b) >= 4:
            house_counts[b.lower()] += 1

    known_surnames = {k for k, v in surname_counts.items() if v >= 5}
    clean_houses = {
        k for k, v in house_counts.items()
        if v >= 3 and k not in FORENAME_TOKENS and k not in known_surnames and k not in OCCUPATION_SURNAMES
    }

    surname_in_trade = defaultdict(list)
    house_in_trade = defaultdict(list)

    for r in rows:
        tr = (r.get("trade") or "").strip()
        if not tr or not re.match(r"^[A-Z][a-zA-Z'\-\.\s]+$", tr):
            continue
        tr_l = tr.lower()
        sur = (r.get("surname") or "").strip()
        fore = (r.get("forename") or "").strip()
        bldg = (r.get("building_name") or "").strip()

        # Check 1: Surname pushed into trade
        if re.match(r"^[A-Z][a-z'\-]+$", tr) and tr_l in known_surnames and tr_l not in OCCUPATION_SURNAMES:
            # Strong signal: surname column holds a forename/initial OR a house-name hint OR forename holds a house-name hint
            sur_is_fore = is_initial_or_forename(sur)
            sur_is_house = bool(HOUSE_HINT_RE.search(sur)) or (sur.lower() in clean_houses)
            fore_is_house = bool(HOUSE_HINT_RE.search(fore)) or (fore.lower() in clean_houses)
            if sur_is_fore or sur_is_house or fore_is_house:
                surname_in_trade[tr].append({
                    "year": r["year"], "street": r["street"], "hn": r["house_number"],
                    "bldg": bldg, "fore": fore, "sur": sur, "tr": tr,
                    "reason": "sur_is_fore" if sur_is_fore else ("sur_is_house" if sur_is_house else "fore_is_house"),
                })
                continue

        # Check 2: House name sitting in trade (non-empty person surname & forename, and trade matches a known building_name >= 3x or house hint)
        if not bldg and sur and fore and tr_l not in known_surnames and tr_l not in OCCUPATION_SURNAMES:
            if (tr_l in house_counts and house_counts[tr_l] >= 3) or HOUSE_HINT_RE.search(tr):
                if len(tr.split()) <= 3 and not any(w in tr_l for w in ("maker", "dealer", "merchant", "agent", "clerk", "driver", "worker", "smith", "fitter", "keeper", "master", "man", "men", "shop", "works", "stores", "office")):
                    house_in_trade[tr].append({
                        "year": r["year"], "street": r["street"], "hn": r["house_number"],
                        "bldg": bldg, "fore": fore, "sur": sur, "tr": tr,
                    })

    print(f"=== SURNAME-IN-TRADE CANDIDATES: {len(surname_in_trade)} distinct trades, {sum(len(v) for v in surname_in_trade.values())} rows ===")
    for tr, items in sorted(surname_in_trade.items(), key=lambda x: -len(x[1]))[:40]:
        s = items[0]
        print(f"  {tr!r:18s} ({len(items):2d}x) | {s['year']} {s['street']} {s['hn']} | bldg={s['bldg']!r} fore={s['fore']!r} sur={s['sur']!r} [{s['reason']}]")

    print(f"\n=== HOUSE-IN-TRADE CANDIDATES: {len(house_in_trade)} distinct trades, {sum(len(v) for v in house_in_trade.values())} rows ===")
    for tr, items in sorted(house_in_trade.items(), key=lambda x: -len(x[1]))[:40]:
        s = items[0]
        print(f"  {tr!r:22s} ({len(items):2d}x) | {s['year']} {s['street']} {s['hn']} | fore={s['fore']!r} sur={s['sur']!r}")

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump({"surname_in_trade": surname_in_trade, "house_in_trade": house_in_trade}, f, indent=2)
    print(f"\nSaved full report to {REPORT_JSON}")


if __name__ == "__main__":
    main()

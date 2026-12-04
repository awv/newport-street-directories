#!/usr/bin/env python3
"""Phase 1 read-only audit of street bleeds, name reversals, and comma splits in data.csv."""

import csv
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_CSV = ROOT / "data.csv"
REPORTS_DIR = ROOT / "reports"

UNAMBIGUOUS_FORE = {
    "william", "wm", "thomas", "thos", "george", "geo", "henry", "hy",
    "charles", "chas", "edward", "edwd", "samuel", "saml", "richard", "richd",
    "robert", "robt", "joseph", "jos", "daniel", "alfred", "arthur", "albert",
    "frederick", "fredk", "walter", "ernest", "frank", "harry", "edwin",
    "herbert", "benjamin", "benj", "stephen", "elizabeth", "elizth", "mary",
    "ann", "sarah", "jane", "margaret", "ellen", "hannah", "harriet", "alice",
    "emma", "louisa", "eliza", "emily", "clara", "charlotte", "catherine",
    "mrs", "miss", "mr", "rev", "dr", "capt", "col", "maj", "sgt",
}
AMBIGUOUS_FORE = {
    "john", "jno", "james", "jas", "david", "evan", "morgan", "thomas",
    "owen", "lewis", "griffith", "howell", "rees", "hughes", "henry",
}
ALL_FORE = UNAMBIGUOUS_FORE | AMBIGUOUS_FORE

TITLE_RE = re.compile(r"^(?:Mrs?\.?|Miss|Rev\.?|Dr\.?|Capt\.?|Col\.?|Maj\.?)(?:\s+.*)?$", re.I)
INITIALS_RE = re.compile(r"^[A-Z]\.?(?:\s*[A-Z]\.?){0,3}$")


def parse_hn(hn: str) -> int | None:
    m = re.match(r"^(\d+)", (hn or "").strip())
    return int(m.group(1)) if m else None


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_CSV, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    # Build street stats, known surnames, and (street, surname_low, fore_first_low) index
    by_ys: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    street_year_counts: dict[str, list[int]] = defaultdict(list)
    street_year_max_hn: dict[str, list[int]] = defaultdict(list)
    surname_counts: Counter[str] = Counter()
    street_name_pairs: dict[str, set[tuple[str, str]]] = defaultdict(set)

    for r in rows:
        yr = (r.get("year") or "").strip()
        st = (r.get("street") or "").strip()
        sur = (r.get("surname") or "").strip()
        fore = (r.get("forename") or "").strip()
        by_ys[(yr, st)].append(r)

        if re.match(r"^[A-Z][a-z'\-]+$", sur):
            surname_counts[sur.lower()] += 1
        if sur and fore:
            street_name_pairs[st].add((sur.lower(), fore.split()[0].lower().rstrip(".")))

    for (yr, st), grp in by_ys.items():
        street_year_counts[st].append(len(grp))
        nums = [n for n in (parse_hn(r.get("house_number", "")) for r in grp) if n is not None]
        if nums:
            street_year_max_hn[st].append(max(nums))

    known_surnames = {k for k, v in surname_counts.items() if v >= 5}

    # 1. Street bleeds
    bleed_rows = []
    for (yr, st), grp in by_ys.items():
        if len(street_year_counts[st]) < 3:
            continue
        med_cnt = statistics.median(street_year_counts[st])
        nums = [n for n in (parse_hn(r.get("house_number", "")) for r in grp) if n is not None]
        max_hn = max(nums) if nums else 0
        med_hn = statistics.median(street_year_max_hn[st]) if street_year_max_hn[st] else 0

        cnt_ratio = len(grp) / med_cnt if med_cnt > 0 else 0
        hn_ratio = max_hn / med_hn if med_hn > 0 else 0

        if (len(grp) >= max(20, 2.2 * med_cnt)) or (max_hn >= max(25, 2.2 * med_hn)):
            bleed_rows.append({
                "year": yr,
                "street": st,
                "row_count": len(grp),
                "median_rows": round(med_cnt, 1),
                "max_hn": max_hn,
                "median_max_hn": round(med_hn, 1),
                "score": round(max(cnt_ratio, hn_ratio), 2),
                "first_hn": (grp[0].get("house_number") or "").strip(),
                "last_hn": (grp[-1].get("house_number") or "").strip(),
            })

    bleed_rows.sort(key=lambda x: (-x["score"], -x["row_count"]))
    with open(REPORTS_DIR / "bleed_candidates.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["year", "street", "row_count", "median_rows", "max_hn", "median_max_hn", "score", "first_hn", "last_hn"],
        )
        w.writeheader()
        w.writerows(bleed_rows)

    # 2. Name reversals
    rev_rows = []
    rev_tiers = Counter()
    for idx, r in enumerate(rows, start=2):
        sur = (r.get("surname") or "").strip()
        fore = (r.get("forename") or "").strip()
        if not sur or not fore:
            continue
        if "," in sur or "," in fore:
            continue
        if re.search(r"(&|\bco\b|\bltd\b|\bbros\b|\bsons?\b)", sur + " " + fore, re.I):
            continue

        sur_first = sur.split()[0].lower().rstrip(".")
        fore_low = fore.lower()
        sur_looks_fore = bool(TITLE_RE.match(sur) or INITIALS_RE.match(sur) or sur_first in ALL_FORE)
        fore_is_sur = bool(re.match(r"^[A-Z][a-z'\-]+$", fore) and fore_low in known_surnames)

        if not (sur_looks_fore and fore_is_sur):
            continue

        st = (r.get("street") or "").strip()
        swapped_exists = (fore_low, sur_first) in street_name_pairs[st]

        if (TITLE_RE.match(sur) or INITIALS_RE.match(sur) or (sur_first in UNAMBIGUOUS_FORE and sur_first not in known_surnames)) and fore_low not in ALL_FORE:
            tier = "tier1_safe"
        elif swapped_exists:
            tier = "tier2_cross_year_verified"
        else:
            tier = "tier3_ambiguous"

        rev_tiers[tier] += 1
        rev_rows.append({
            "csv_line": idx,
            "tier": tier,
            "year": r.get("year", ""),
            "street": st,
            "house_number": r.get("house_number", ""),
            "surname": sur,
            "forename": fore,
            "trade": r.get("trade", ""),
        })

    with open(REPORTS_DIR / "reversal_candidates.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["csv_line", "tier", "year", "street", "house_number", "surname", "forename", "trade"],
        )
        w.writeheader()
        w.writerows(rev_rows)

    # 3. Comma splits
    comma_rows = []
    comma_kinds = Counter()
    for idx, r in enumerate(rows, start=2):
        sur = (r.get("surname") or "").strip()
        fore = (r.get("forename") or "").strip()
        if "," not in sur and "," not in fore:
            continue
        if re.search(r"(&|\bco\b|\bltd\b|\bbros\b)", sur + " " + fore, re.I):
            continue

        if "," in sur and not fore:
            kind = "sur_comma_empty_fore"
        elif "," in sur:
            kind = "sur_comma_nonempty_fore"
        elif "," in fore and re.search(r"\b(?:Esq|J\.?P\.?|M\.?D\.?|C\.?E\.?|junr|senr)\b", fore, re.I):
            kind = "fore_title_or_suffix_comma"
        else:
            kind = "fore_other_comma"

        comma_kinds[kind] += 1
        comma_rows.append({
            "csv_line": idx,
            "kind": kind,
            "year": r.get("year", ""),
            "street": r.get("street", ""),
            "house_number": r.get("house_number", ""),
            "building_name": r.get("building_name", ""),
            "surname": sur,
            "forename": fore,
            "trade": r.get("trade", ""),
        })

    with open(REPORTS_DIR / "comma_candidates.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["csv_line", "kind", "year", "street", "house_number", "building_name", "surname", "forename", "trade"],
        )
        w.writeheader()
        w.writerows(comma_rows)

    print(f"1. Bleed candidates: {len(bleed_rows)} -> reports/bleed_candidates.csv")
    for b in bleed_rows[:15]:
        print(f"   {b['year']} {b['street']:28s} rows={b['row_count']} (med {b['median_rows']}) max_hn={b['max_hn']} (med {b['median_max_hn']}) score={b['score']}")

    print(f"\n2. Reversal candidates: {len(rev_rows)} -> reports/reversal_candidates.csv")
    for k, v in rev_tiers.most_common():
        print(f"   {k}: {v}")

    print(f"\n3. Comma candidates: {len(comma_rows)} -> reports/comma_candidates.csv")
    for k, v in comma_kinds.most_common():
        print(f"   {k}: {v}")

    # 4. Structural / trade-bleed anomalies (forename in trade, surname in building_name, nav junk / street headers)
    struct_counts = Counter()
    for r in rows:
        hn = (r.get("house_number") or "").strip()
        bldg = (r.get("building_name") or "").strip()
        sur = (r.get("surname") or "").strip()
        fore = (r.get("forename") or "").strip()
        tr = (r.get("trade") or "").strip()
        if not any((hn, bldg, sur, fore, tr)):
            struct_counts["empty_row"] += 1
        elif "back to previous page" in (sur + " " + fore + " " + tr).lower() or "back to search" in (sur + " " + fore + " " + tr).lower():
            struct_counts["nav_junk"] += 1
        elif bldg and not fore and bldg.lower() in known_surnames and (TITLE_RE.match(sur) or (sur.split()[0].lower().rstrip(".") in ALL_FORE if sur else False)):
            struct_counts["bldg_is_surname"] += 1
        elif sur and not fore and tr and re.match(r"^[A-Z][a-z'\-]+$", sur):
            first_tr = tr.split(",")[0].strip()
            if TITLE_RE.match(first_tr) or (first_tr.split()[0].lower().rstrip(".") in ALL_FORE if first_tr else False):
                struct_counts["fore_in_trade"] += 1

    print(f"\n4. Structural / trade-bleed anomalies: {sum(struct_counts.values())}")
    for k, v in struct_counts.most_common():
        print(f"   {k}: {v}")


if __name__ == "__main__":
    main()

import collections
import csv
import html as html_lib
import io
import os
import re

import qrcode
import qrcode.image.svg

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
EXP_DIR = os.path.dirname(SCRIPT_DIR)
DIR_PROJECT = os.path.dirname(EXP_DIR)
SRC_CSV = os.path.join(DIR_PROJECT, "data.csv")
OUT_HTML = os.path.join(EXP_DIR, "html", "blewitt_street_4_dossier.html")

FORENAME_MAP = {
    "Wm": "William", "Geo": "George", "Thos": "Thomas", "Chas": "Charles",
    "Jas": "James", "Jno": "John", "Hy": "Henry", "Robt": "Robert",
    "Richd": "Richard", "Saml": "Samuel", "Edwd": "Edward", "Fredk": "Frederick",
    "Alf": "Alfred", "Alfd": "Alfred", "Arth": "Arthur", "Benj": "Benjamin",
    "Danl": "Daniel", "Eliz": "Elizabeth", "Herbt": "Herbert", "Jos": "Joseph",
}


def clean_str(s):
    return re.sub(r"\s+", " ", (s or "").strip()).strip(",")


def expand_forename(fn):
    if not fn:
        return ""
    out = []
    for w in fn.split(" "):
        cw = w.rstrip(".")
        out.append(FORENAME_MAP.get(w, FORENAME_MAP.get(cw, w)))
    return " ".join(out)


def extract_blewitt_4():
    rows_target = []
    neighbours = collections.defaultdict(list)

    with open(SRC_CSV, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            yr_s = clean_str(row.get("year"))
            if not yr_s.isdigit():
                continue
            yr = int(yr_s)
            st = clean_str(row.get("street")).lower()
            hn = clean_str(row.get("house_number"))
            fn = expand_forename(clean_str(row.get("forename")))
            sn = clean_str(row.get("surname"))
            name = f"{fn} {sn}".strip() or clean_str(row.get("building_name")) or "Unnamed occupant"
            trade = clean_str(row.get("trade"))

            if st == "blewitt street" and hn == "4":
                # Clean known 1905 OCR quirk: "Chas. plasterer Hancock"
                if "plasterer" in name.lower():
                    name = "Charles Hancock"
                    trade = "Plasterer"
                if trade == "Ship Car.":
                    trade = "Ship Carpenter"
                if trade == "Steel Worker":
                    trade = "Steelworker"
                rows_target.append({
                    "year": yr,
                    "name": name,
                    "surname": sn.lower(),
                    "trade": trade,
                })
            elif st == "blewitt street" and hn in ("2", "6"):
                neighbours[(hn, yr)].append(f"{name} ({trade})" if trade else name)

    rows_target.sort(key=lambda r: (r["year"], r["name"]))
    merged = []
    for r in rows_target:
        key = re.sub(r"[^a-z0-9]+", "", r["name"].lower())
        match = None
        for m in reversed(merged):
            if m["_key"] == key and (r["year"] - m["last_year"]) <= 25:
                match = m
                break
        if match:
            match["last_year"] = max(match["last_year"], r["year"])
            if r["trade"] and len(r["trade"]) > len(match["trade"]):
                match["trade"] = r["trade"]
        else:
            merged.append({
                "_key": key,
                "first_year": r["year"],
                "last_year": r["year"],
                "name": r["name"],
                "surname": r["surname"],
                "trade": r["trade"],
            })

    for i in range(1, len(merged)):
        sn_prev = merged[i - 1]["surname"]
        sn_curr = merged[i]["surname"]
        if sn_curr and len(sn_curr) > 2 and sn_curr == sn_prev and merged[i]["_key"] != merged[i - 1]["_key"]:
            merged[i]["family_handoff"] = True

    return rows_target, merged, neighbours


def make_qr_svg(url):
    qr = qrcode.QRCode(box_size=3, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    buf = io.BytesIO()
    img.save(buf)
    return buf.getvalue().decode("utf-8").replace("<svg ", '<svg class="qr-svg" ', 1)


def build_blewitt_4_svg():
    # Wide 880x440 landscape elevation:
    # Left neighbour (No. 2) x=0..220 (steps slightly up), No. 4 x=220..660 (width 440), Right neighbour (No. 6) x=660..880 (steps slightly down)
    INK = "#252320"
    BLUE_WALL = "#B9D7E8"
    NEIGHBOUR = "#D4CEC2"
    WHITE = "#F7F7F5"
    SILL = "#3A3B3D"
    BRICK = "#A6533D"
    GLASS_TOP = "#6E8292"
    GLASS_BOT = "#2B3640"

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 440" width="880" height="440" id="blewitt-4-svg">',
        f"""  <defs>
    <linearGradient id="bw4-daySky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#DCE8F2"/>
      <stop offset="100%" stop-color="#F5F3EE"/>
    </linearGradient>
    <linearGradient id="bw4-duskSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#192338"/>
      <stop offset="65%" stop-color="#3B4566"/>
      <stop offset="100%" stop-color="#8C6B6E"/>
    </linearGradient>
    <linearGradient id="bw4-glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{GLASS_TOP}"/>
      <stop offset="100%" stop-color="{GLASS_BOT}"/>
    </linearGradient>
    <radialGradient id="bw4-warm" cx="50%" cy="55%" r="65%">
      <stop offset="0%" stop-color="#FFF2BD"/>
      <stop offset="55%" stop-color="#F7C45F"/>
      <stop offset="100%" stop-color="#C97D2E"/>
    </radialGradient>
  </defs>""",
        '<rect x="0" y="0" width="880" height="440" fill="url(#bw4-daySky)"/>',
        '<rect class="dusk-sky" x="0" y="0" width="880" height="440" fill="url(#bw4-duskSky)"/>',
        # Brick chimney stack on right-center of No. 4 + left neighbour chimney
        f'<rect x="210" y="16" width="38" height="48" fill="{BRICK}" stroke="{INK}" stroke-width="1.1"/>',
        f'<rect x="218" y="8" width="8" height="8" fill="#C48668" stroke="{INK}" stroke-width="0.9"/>',
        f'<rect x="498" y="24" width="54" height="46" fill="{BRICK}" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="508" y="16" width="8" height="8" fill="#C48668" stroke="{INK}" stroke-width="0.9"/>',
        f'<rect x="528" y="16" width="8" height="8" fill="#C48668" stroke="{INK}" stroke-width="0.9"/>',
        # Left neighbour (muted oatmeal pebbledash, stepped up slightly)
        '<g opacity="0.65">',
        f'  <rect x="0" y="54" width="220" height="328" fill="{NEIGHBOUR}" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="0" y="46" width="220" height="8" fill="#46433E"/>',
        f'  <rect x="64" y="82" width="76" height="86" fill="#52606D" stroke="{WHITE}" stroke-width="2.5"/>',
        f'  <path d="M 68 382 L 68 258 A 34 24 0 0 1 136 258 L 136 382 Z" fill="#BEB7AA" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="76" y="266" width="52" height="116" fill="{WHITE}" stroke="{INK}" stroke-width="1"/>',
        '</g>',
        # Right neighbour (muted oatmeal pebbledash, stepped down slightly)
        '<g opacity="0.65">',
        f'  <rect x="660" y="82" width="220" height="312" fill="{NEIGHBOUR}" stroke="{INK}" stroke-width="1"/>',
        f'  <polygon points="660,82 880,82 880,66 660,66" fill="#5A554E" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="734" y="112" width="74" height="84" fill="#52606D" stroke="{WHITE}" stroke-width="2.5"/>',
        f'  <rect x="734" y="246" width="74" height="90" fill="#52606D" stroke="{WHITE}" stroke-width="2.5"/>',
        '</g>',
        # Main No. 4 Pale Blue Textured Render Facade (x=220..660, width=440)
        '<g class="house-group">',
        f'  <rect x="220" y="68" width="440" height="320" fill="{BLUE_WALL}" stroke="{INK}" stroke-width="1.5"/>',
        # Roof eaves & white gutter
        f'  <rect x="218" y="62" width="444" height="8" fill="{WHITE}" stroke="{INK}" stroke-width="1.1"/>',
        # Dark base plinth
        f'  <rect x="220" y="374" width="440" height="14" fill="#323335" stroke="{INK}" stroke-width="1"/>',
        # Left white downpipe & right dark downpipe
        f'  <rect x="223" y="70" width="6" height="304" fill="{WHITE}" stroke="{INK}" stroke-width="0.8"/>',
        f'  <rect x="652" y="70" width="6" height="304" fill="#2A2C2E" stroke="{INK}" stroke-width="0.8"/>',
    ]

    def upvc_window(cx, y, w=78, h=96, soft=False):
        x = cx - w / 2
        cls = "room-light room-light--soft" if soft else "room-light"
        return "\n".join([
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#bw4-glass)" stroke="{INK}" stroke-width="1.2"/>',
            f'  <rect class="{cls}" x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="url(#bw4-warm)"/>',
            f'  <rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="none" stroke="{WHITE}" stroke-width="4"/>',
            # Top tilt-vent transom bar
            f'  <line x1="{x+2}" y1="{y+24}" x2="{x+w-2}" y2="{y+24}" stroke="{WHITE}" stroke-width="3.5"/>',
            f'  <line x1="{x+2}" y1="{y+24}" x2="{x+w-2}" y2="{y+24}" stroke="{INK}" stroke-width="0.8"/>',
            # Dark stone sill
            f'  <rect x="{x-6}" y="{y+h+1}" width="{w+12}" height="6" fill="{SILL}" stroke="{INK}" stroke-width="1"/>',
        ])

    # Upper floor windows (left cx=334, right cx=546)
    parts.append(upvc_window(334, 98, w=76, h=92, soft=True))
    parts.append(upvc_window(546, 102, w=76, h=92, soft=True))
    # Ground floor left window + air brick
    parts.append(upvc_window(334, 240, w=76, h=96))
    parts.append(f'  <rect x="324" y="352" width="16" height="9" fill="#DCE0E4" stroke="{INK}" stroke-width="0.8"/>')

    # Ground floor right: Recessed Arched Doorway + White Door with Number 4 (cx=546)
    parts.extend([
        f'  <path d="M 508 388 L 508 262 A 38 26 0 0 1 584 262 L 584 388 Z" fill="#9BBAD0" stroke="{INK}" stroke-width="1.2"/>',
        f'  <rect x="515" y="264" width="62" height="124" fill="{WHITE}" stroke="{INK}" stroke-width="1.2"/>',
        # Semicircular fanlight in door
        f'  <path d="M 529 294 A 17 14 0 0 1 563 294 Z" fill="url(#bw4-glass)" stroke="{INK}" stroke-width="1"/>',
        f'  <path class="room-light" d="M 530 293 A 16 13 0 0 1 562 293 Z" fill="url(#bw4-warm)"/>',
        # Door number 4 in gold
        f'  <text x="546" y="309" text-anchor="middle" font-family="Georgia, serif" font-size="11" font-weight="bold" fill="#B58E2E">4</text>',
        # Door panels & letterbox
        f'  <rect x="524" y="316" width="18" height="24" fill="none" stroke="#D2D5D9" stroke-width="1.2"/>',
        f'  <rect x="550" y="316" width="18" height="24" fill="none" stroke="#D2D5D9" stroke-width="1.2"/>',
        f'  <rect x="524" y="348" width="18" height="28" fill="none" stroke="#D2D5D9" stroke-width="1.2"/>',
        f'  <rect x="550" y="348" width="18" height="28" fill="none" stroke="#D2D5D9" stroke-width="1.2"/>',
        f'  <rect x="538" y="341" width="16" height="4" fill="#6F747A"/>',
    ])
    parts.append("</g>")

    # Forecourt pavement & kerb
    parts.extend([
        f'<rect x="0" y="388" width="880" height="28" fill="#7D7A75" stroke="{INK}" stroke-width="1.1"/>',
        f'<rect x="506" y="388" width="80" height="28" fill="#9E9A93" stroke="{INK}" stroke-width="0.9"/>',
        '<rect x="0" y="416" width="880" height="24" fill="#423F3C"/>',
        '<rect class="dusk-shade" x="0" y="0" width="880" height="440" fill="#141C2E" pointer-events="none"/>',
        "</svg>",
    ])
    return "\n".join(parts)


def build_automated_summary(raw_rows, merged):
    years = [r["year"] for r in raw_rows]
    earliest, latest = min(years), max(years)

    trades = []
    for m in merged:
        if m["trade"] and m["trade"] not in trades:
            trades.append(m["trade"])

    longest = max(merged, key=lambda m: (m["last_year"] - m["first_year"], m["first_year"]))
    l_span = f"{longest['first_year']}–{longest['last_year']}" if longest["first_year"] != longest["last_year"] else str(longest["first_year"])

    parts = [
        f"Recorded across {len(raw_rows)} Newport street directory entries from {earliest} to {latest}, "
        f"covering just {len(merged)} distinct tenant and household periods—reflecting remarkable long-term stability."
    ]
    if trades:
        parts.append(
            "Occupiers worked across maritime, building, and industrial trades including "
            + ", ".join(trades[:-1])
            + (f", and {trades[-1]}" if len(trades) > 1 else trades[0])
            + "."
        )
    parts.append(
        f"Notably, {longest['name']} ({longest['trade'] or 'Resident'}) remained here for {l_span}, "
        "followed by the Jenkins family from 1924 through 1971."
    )
    return " ".join(parts)


def main():
    raw_rows, merged, neighbours = extract_blewitt_4()
    svg_str = build_blewitt_4_svg()
    qr_svg = make_qr_svg("https://newportcornucopia.co.uk")

    years = [r["year"] for r in raw_rows]
    earliest, latest = min(years), max(years)
    auto_summary = build_automated_summary(raw_rows, merged)

    longest = max(merged, key=lambda m: (m["last_year"] - m["first_year"], m["first_year"]))
    longest_span = f"{longest['first_year']}–{longest['last_year']}"

    neigh_rows = []
    for yr in (1895, 1924, 1950):
        n2 = ", ".join(neighbours.get(("2", yr), [])) or "—"
        n6 = ", ".join(neighbours.get(("6", yr), [])) or "—"
        neigh_rows.append(
            f'        <div class="neigh-card"><span class="neigh-yr">{yr}</span>'
            f'<div><strong>No. 2:</strong> {html_lib.escape(n2)}<br/><strong>No. 6:</strong> {html_lib.escape(n6)}</div></div>'
        )

    dir_items = []
    for m in merged:
        era = f"{m['first_year']}" if m["first_year"] == m["last_year"] else f"{m['first_year']} – {m['last_year']}"
        name = html_lib.escape(m["name"])
        trade = html_lib.escape(m["trade"])
        extra = f" &mdash; {trade}" if trade else ""
        badges = ' <span class="badge-fam">Family continuity</span>' if m.get("family_handoff") else ""
        dir_items.append(
            f'          <li><span class="d-era">{era}</span>'
            f'<span class="d-main"><strong>{name}</strong><span class="d-role">{extra}</span>{badges}</span></li>'
        )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>4 Blewitt Street — Newport Street Directory</title>
  <style>
    :root {{
      --bg: #151b26;
      --surface: #1f2736;
      --ink: #eceef2;
      --muted: #a6b0c3;
      --accent: #7aa7e0;
      --gold: #e0bd63;
      --border: #2e384d;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; line-height: 1.45; }}
    .dossier {{ max-width: 920px; margin: 0 auto; padding: 1.75rem 1.5rem 2.5rem; }}
    .top-bar {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; flex-wrap: wrap; margin-bottom: 1rem; }}
    .eyebrow {{ text-transform: uppercase; letter-spacing: 0.14em; font-size: 0.74rem; font-weight: 700; color: var(--accent); margin: 0 0 0.3rem; }}
    h1 {{ font-family: Georgia, "Times New Roman", serif; font-size: clamp(1.8rem, 3.5vw, 2.4rem); line-height: 1.15; margin: 0 0 0.25rem; }}
    .subtitle {{ color: var(--muted); font-size: 0.96rem; margin: 0; }}
    .btn {{ appearance: none; border: 1px solid var(--accent); background: var(--accent); color: #111622; border-radius: 6px; padding: 0.45rem 0.9rem; font-size: 0.85rem; font-weight: 600; cursor: pointer; }}
    .hero-frame {{ background: #10151f; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; margin-bottom: 1rem; }}
    .hero-frame svg {{ display: block; width: 100%; height: auto; }}
    .dusk-sky {{ opacity: 1; }}
    .dusk-shade {{ opacity: 0.20; }}
    .room-light {{ opacity: 0.32; transition: opacity 0.28s ease; pointer-events: none; }}
    .room-light--soft {{ opacity: 0.12; }}
    .house-group:hover .room-light {{ opacity: 0.96; }}
    .house-group:hover .room-light--soft {{ opacity: 0.65; }}

    .stats-strip {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.75rem; margin-bottom: 1rem; }}
    @media (max-width: 680px) {{ .stats-strip {{ grid-template-columns: 1fr; }} }}
    .stat-box {{ background: var(--surface); border: 1px solid var(--border); border-radius: 7px; padding: 0.65rem 0.85rem; }}
    .stat-label {{ display: block; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin-bottom: 0.15rem; }}
    .stat-val {{ font-family: Georgia, serif; font-size: 0.96rem; font-weight: 700; color: var(--ink); }}

    .panel {{ background: var(--surface); border: 1px solid var(--border); border-top: 3px solid var(--accent); border-radius: 8px; padding: 0.95rem 1.15rem; margin-bottom: 1rem; }}
    .panel h2 {{ font-family: Georgia, "Times New Roman", serif; font-size: 1.04rem; margin: 0 0 0.5rem; color: var(--gold); }}
    .summary-text {{ margin: 0 0 0.7rem; font-size: 0.9rem; }}

    .era-bar {{ display: flex; height: 10px; border-radius: 999px; overflow: hidden; background: #141a24; border: 1px solid var(--border); }}
    .era-seg-mar {{ width: 26%; background: #4a78b5; }}
    .era-seg-han {{ width: 28%; background: #6b9b7e; }}
    .era-seg-jen {{ width: 46%; background: #d4a64a; }}
    .era-legend {{ display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 0.4rem; font-size: 0.75rem; color: var(--muted); }}
    .era-dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }}

    .dir-list {{ list-style: none; margin: 0; padding: 0; columns: 2; column-gap: 1.65rem; }}
    @media (max-width: 680px) {{ .dir-list {{ columns: 1; }} }}
    .dir-list li {{ display: flex; gap: 0.5rem; align-items: baseline; font-size: 0.85rem; padding: 0.3rem 0; border-bottom: 1px solid rgba(255,255,255,0.06); break-inside: avoid; }}
    .d-era {{ flex: 0 0 84px; font-size: 0.76rem; font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }}
    .d-main {{ flex: 1; min-width: 0; }}
    .d-role {{ color: var(--muted); font-style: italic; }}
    .badge-fam {{ display: inline-block; margin-left: 4px; font-size: 0.68rem; font-weight: 700; color: #111622; background: var(--gold); padding: 0.05rem 0.35rem; border-radius: 3px; vertical-align: middle; }}

    .neigh-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.75rem; }}
    @media (max-width: 720px) {{ .neigh-grid {{ grid-template-columns: 1fr; }} }}
    .neigh-card {{ background: rgba(15, 20, 30, 0.45); border: 1px solid var(--border); border-radius: 6px; padding: 0.55rem 0.75rem; font-size: 0.8rem; }}
    .neigh-yr {{ display: inline-block; font-size: 0.72rem; font-weight: 700; color: var(--accent); margin-bottom: 0.2rem; }}

    .site-footer {{ margin-top: 0.75rem; font-size: 0.82rem; color: var(--muted); display: flex; justify-content: space-between; align-items: center; gap: 1rem; }}
    .qr-wrap {{ display: flex; align-items: center; gap: 0.5rem; }}
    .qr-svg {{ width: 42px; height: 42px; background: #fff; padding: 2px; border-radius: 3px; }}

    @page {{ size: A4 portrait; margin: 9mm 12mm; }}
    @media print {{
      body {{ background: #ffffff !important; color: #1f1c18 !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
      .dossier {{ max-width: 100%; padding: 0; }}
      .actions {{ display: none !important; }}
      .top-bar {{ margin-bottom: 6px; border-bottom: 1.5px solid #2b2825; padding-bottom: 5px; }}
      .eyebrow {{ color: #1e467a; font-size: 8.5pt; margin-bottom: 1px; }}
      h1 {{ font-size: 19pt; color: #1f1c18; }}
      .subtitle {{ color: #5a534c; font-size: 9pt; }}
      .hero-frame {{ background: transparent !important; border: 1px solid #c9c0b1; border-radius: 4px; margin-bottom: 8px; display: block; }}
      .hero-frame svg {{ display: block; width: 100%; max-width: 100%; max-height: 82mm; }}
      .dusk-sky, .dusk-shade, .room-light {{ opacity: 0 !important; }}
      .stats-strip {{ gap: 8px; margin-bottom: 8px; }}
      .stat-box {{ background: #fcfaf5 !important; border: 1px solid #d5ccb9; padding: 5px 8px; border-radius: 4px; }}
      .stat-label {{ font-size: 6.8pt; color: #5a534c; }}
      .stat-val {{ font-size: 8.5pt; color: #1f1c18; }}
      .panel {{ background: #fcfaf5 !important; border: 1px solid #d5ccb9; border-top: 2.5px solid #1e467a; border-radius: 4px; padding: 7px 10px; margin-bottom: 7px; }}
      .panel h2 {{ color: #1e467a; font-size: 9.8pt; margin-bottom: 4px; }}
      .summary-text {{ color: #2b2825; font-size: 8.3pt; line-height: 1.38; margin-bottom: 5px; }}
      .era-bar {{ height: 7px; border-color: #c9c0b1; }}
      .era-legend {{ font-size: 7pt; color: #5a534c; margin-top: 3px; }}
      .dir-list {{ columns: 2; column-gap: 14px; }}
      .dir-list li {{ font-size: 8pt; padding: 2.5px 0; border-bottom: 1px solid #e6dfd1; break-inside: avoid; }}
      .d-era {{ flex: 0 0 66px; font-size: 7.4pt; color: #1e467a; }}
      .d-role {{ color: #5a534c; }}
      .badge-fam {{ font-size: 6.3pt; padding: 0 4px; background: #e8c973; }}
      .neigh-grid {{ gap: 8px; }}
      .neigh-card {{ background: #f5f2ea !important; border-color: #d5ccb9; padding: 5px 8px; font-size: 7.4pt; }}
      .neigh-yr {{ font-size: 7pt; color: #1e467a; margin-bottom: 1px; }}
      .site-footer {{ margin-top: 6px; font-size: 7.5pt; color: #5a534c; }}
      .qr-svg {{ width: 34px; height: 34px; border: 1px solid #d5ccb9; }}
    }}
  </style>
</head>
<body>
  <main class="dossier">
    <header class="top-bar">
      <div>
        <p class="eyebrow">NEWPORT STREET DIRECTORY</p>
        <h1>4 Blewitt Street</h1>
        <p class="subtitle">A record of this property from {earliest} to {latest}</p>
      </div>
      <div class="actions">
        <button class="btn" type="button" onclick="window.print()">Print / Save A4 PDF</button>
      </div>
    </header>

    <div class="hero-frame">
      {svg_str}
    </div>

    <div class="stats-strip">
      <div class="stat-box">
        <span class="stat-label">Recorded Span</span>
        <span class="stat-val">{earliest}–{latest} ({len(raw_rows)} entries)</span>
      </div>
      <div class="stat-box">
        <span class="stat-label">Longest-Standing Occupant</span>
        <span class="stat-val">{html_lib.escape(longest["name"])} ({longest_span})</span>
      </div>
      <div class="stat-box">
        <span class="stat-label">Household Stability</span>
        <span class="stat-val">Only {len(merged)} households in {latest - earliest} yrs</span>
      </div>
    </div>

    <section class="panel">
      <h2>Directory Summary</h2>
      <p class="summary-text">{html_lib.escape(auto_summary)}</p>
      <div class="era-bar" aria-label="Property occupancy timeline">
        <span class="era-seg-mar" title="Early Trades &amp; Maritime (1862–1887)"></span>
        <span class="era-seg-han" title="Charles Hancock, Plasterer (1890–1920)"></span>
        <span class="era-seg-jen" title="Jenkins Family (1924–1971)"></span>
      </div>
      <div class="era-legend">
        <span><i class="era-dot" style="background:#4a78b5"></i>1862–1887: Maritime &amp; Smith</span>
        <span><i class="era-dot" style="background:#6b9b7e"></i>1890–1920: Charles Hancock (Plasterer)</span>
        <span><i class="era-dot" style="background:#d4a64a"></i>1924–1971: Jenkins Family (Steelworker &amp; Descendants)</span>
      </div>
    </section>

    <section class="panel">
      <h2>Chronological Tenant &amp; Occupant Record ({earliest} &ndash; {latest})</h2>
      <ol class="dir-list">
{chr(10).join(dir_items)}
      </ol>
    </section>

    <section class="panel">
      <h2>Next-Door Neighbours (Nos. 2 &amp; 6 Blewitt Street)</h2>
      <div class="neigh-grid">
{chr(10).join(neigh_rows)}
      </div>
    </section>

    <footer class="site-footer">
      <span>A Newport Cornucopia Project</span>
      <span class="qr-wrap"><span>Scan for online directory</span>{qr_svg}</span>
    </footer>
  </main>
</body>
</html>
"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Wrote {OUT_HTML} ({len(merged)} periods, {len(raw_rows)} rows)")


if __name__ == "__main__":
    main()

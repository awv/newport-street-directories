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
OUT_HTML = os.path.join(EXP_DIR, "html", "clytha_park_5_dossier.html")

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


def extract_all_context():
    rows_target = []
    neighbours = collections.defaultdict(list)

    with open(SRC_CSV, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            yr_s = clean_str(row.get("year"))
            if not yr_s.isdigit():
                continue
            yr = int(yr_s)
            st = clean_str(row.get("street"))
            st_l = st.lower()
            hn = clean_str(row.get("house_number"))
            fn = expand_forename(clean_str(row.get("forename")))
            sn = clean_str(row.get("surname"))
            name = f"{fn} {sn}".strip() or clean_str(row.get("building_name")) or "Unnamed occupant"
            trade = clean_str(row.get("trade"))
            bname = clean_str(row.get("building_name"))

            if "broughton" in (name + " " + trade + " " + bname).lower():
                continue

            if st_l == "clytha park road" and hn == "5":
                rows_target.append({
                    "year": yr,
                    "name": name,
                    "surname": sn.lower(),
                    "trade": trade,
                    "building_name": bname,
                })
            elif st_l == "clytha park road" and hn in ("3", "7"):
                neighbours[(hn, yr)].append(f"{name} ({trade})" if trade else name)

    rows_target.sort(key=lambda r: (r["year"], r["name"]))
    merged = []
    for r in rows_target:
        key = re.sub(r"[^a-z0-9]+", "", r["name"].lower())
        match = None
        for m in reversed(merged):
            if m["_key"] == key and (r["year"] - m["last_year"]) <= 10:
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
                "building_name": r["building_name"],
            })

    # Family continuity detection (consecutive entries at this address sharing a surname)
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
    svg_txt = buf.getvalue().decode("utf-8")
    svg_txt = svg_txt.replace("<svg ", '<svg class="qr-svg" ', 1)
    return svg_txt


def build_clytha_5_svg():
    INK = "#252320"
    STUCCO = "#F4F2EC"
    NEIGHBOUR = "#E4E0D8"
    SHOP_BLACK = "#1E2022"
    SHOP_GREEN = "#7AB57D"
    GLASS_TOP = "#6D8091"
    GLASS_BOT = "#2B353F"

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 480" width="880" height="480" id="clytha-5-svg">',
        f"""  <defs>
    <linearGradient id="c5-daySky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#E6EDF2"/>
      <stop offset="100%" stop-color="#F6F3EC"/>
    </linearGradient>
    <linearGradient id="c5-duskSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#192338"/>
      <stop offset="65%" stop-color="#3B4566"/>
      <stop offset="100%" stop-color="#8C6B6E"/>
    </linearGradient>
    <linearGradient id="c5-glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{GLASS_TOP}"/>
      <stop offset="100%" stop-color="{GLASS_BOT}"/>
    </linearGradient>
    <radialGradient id="c5-warm" cx="50%" cy="55%" r="65%">
      <stop offset="0%" stop-color="#FFF2BD"/>
      <stop offset="55%" stop-color="#F7C45F"/>
      <stop offset="100%" stop-color="#C97D2E"/>
    </radialGradient>
  </defs>""",
        '<rect x="0" y="0" width="880" height="480" fill="url(#c5-daySky)"/>',
        '<rect class="dusk-sky" x="0" y="0" width="880" height="480" fill="url(#c5-duskSky)"/>',
        '<g opacity="0.65">',
        f'  <rect x="0" y="54" width="245" height="394" fill="{NEIGHBOUR}" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="0" y="44" width="245" height="10" fill="#504C47" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="52" y="84" width="56" height="74" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="148" y="84" width="56" height="74" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="52" y="192" width="56" height="78" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="148" y="192" width="56" height="78" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="0" y="308" width="245" height="140" fill="#ECEAE4" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="0" y="308" width="245" height="22" fill="#D8D5CE" stroke="{INK}" stroke-width="0.9"/>',
        '</g>',
        '<g opacity="0.65">',
        f'  <rect x="635" y="24" width="245" height="424" fill="{NEIGHBOUR}" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="635" y="14" width="245" height="10" fill="#46423E" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="676" y="64" width="56" height="76" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="772" y="64" width="56" height="76" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="676" y="180" width="56" height="80" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="772" y="180" width="56" height="80" fill="#52606D" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="635" y="298" width="245" height="150" fill="#232826" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="645" y="308" width="225" height="22" fill="#182220" stroke="#36423E" stroke-width="0.9"/>',
        '</g>',
        '<g class="house-group">',
        f'  <rect x="245" y="40" width="390" height="408" fill="{STUCCO}" stroke="{INK}" stroke-width="1.6"/>',
        f'  <polygon points="240,40 640,40 632,22 248,22" fill="#4B4743" stroke="{INK}" stroke-width="1.3"/>',
        f'  <rect x="240" y="38" width="400" height="9" fill="#2A2B2D" stroke="{INK}" stroke-width="1.2"/>',
        f'  <rect x="628" y="47" width="7" height="401" fill="#323437" stroke="{INK}" stroke-width="0.9"/>',
    ]

    def sash_win(cx, y, w=68, h=80, open_bottom=False, soft=False):
        x = cx - w / 2
        cls = "room-light room-light--soft" if soft else "room-light"
        s = [
            f'  <rect x="{x-9}" y="{y-7}" width="{w+18}" height="{h+11}" fill="#ECE9E0" stroke="{INK}" stroke-width="1.1"/>',
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#c5-glass)" stroke="{INK}" stroke-width="1.2"/>',
            f'  <rect class="{cls}" x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" fill="url(#c5-warm)"/>',
            f'  <rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="none" stroke="#F7F5F0" stroke-width="2.5"/>',
            f'  <line x1="{x}" y1="{y+h*0.5}" x2="{x+w}" y2="{y+h*0.5}" stroke="#F7F5F0" stroke-width="3"/>',
        ]
        for f in (0.33, 0.67):
            s.append(f'  <line x1="{x+w*f}" y1="{y+2}" x2="{x+w*f}" y2="{y+h-2}" stroke="#F7F5F0" stroke-width="1.5"/>')
        for f in (0.25, 0.75):
            s.append(f'  <line x1="{x+2}" y1="{y+h*f}" x2="{x+w-2}" y2="{y+h*f}" stroke="#F7F5F0" stroke-width="1.5"/>')
        if open_bottom:
            s.append(f'  <rect x="{x+2}" y="{y+h-13}" width="{w-4}" height="11" fill="#181C20" opacity="0.88"/>')
        s.append(f'  <rect x="{x-11}" y="{y+h+2}" width="{w+22}" height="7" fill="#2A2B2D" stroke="{INK}" stroke-width="1.1"/>')
        s.append(f'  <rect x="{x-7}" y="{y+h+9}" width="8" height="5" fill="#2A2B2D"/>')
        s.append(f'  <rect x="{x+w-1}" y="{y+h+9}" width="8" height="5" fill="#2A2B2D"/>')
        return "\n".join(s)

    parts.append(sash_win(348, 68, w=66, h=76, open_bottom=True, soft=True))
    parts.append(sash_win(510, 68, w=66, h=76, soft=True))
    parts.append(sash_win(348, 178, w=72, h=82))
    parts.append(sash_win(510, 178, w=72, h=82))
    parts.append(f'  <line x1="598" y1="218" x2="618" y2="218" stroke="{INK}" stroke-width="2"/>')
    parts.append(f'  <rect x="604" y="207" width="14" height="22" fill="#DCD8CF" stroke="{INK}" stroke-width="1"/>')

    parts.extend([
        f'  <rect x="245" y="294" width="390" height="154" fill="{SHOP_BLACK}" stroke="{INK}" stroke-width="1.4"/>',
        f'  <rect x="241" y="286" width="398" height="10" fill="#2C2E30" stroke="{INK}" stroke-width="1.2"/>',
        f'  <rect x="247" y="296" width="18" height="28" fill="#2C2E30" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="615" y="296" width="18" height="28" fill="#2C2E30" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="268" y="299" width="344" height="25" fill="#181A1C" stroke="#3B3E42" stroke-width="1"/>',
        f'  <text x="355" y="316" text-anchor="middle" font-family="Georgia, serif" font-size="14" font-weight="bold" fill="{SHOP_GREEN}">The Cellar Door</text>',
        f'  <text x="512" y="315" text-anchor="middle" font-family="Georgia, serif" font-size="10" fill="{SHOP_GREEN}" opacity="0.92">Real Cider &amp; Ale House</text>',
        f'  <rect x="268" y="330" width="66" height="118" fill="#181A1C" stroke="#35383C" stroke-width="1.2"/>',
        f'  <rect x="275" y="336" width="52" height="13" fill="#232629" stroke="#111" stroke-width="0.8"/>',
        f'  <rect x="277" y="356" width="21" height="38" fill="#202326" stroke="#111" stroke-width="0.8"/>',
        f'  <rect x="304" y="356" width="21" height="38" fill="#202326" stroke="#111" stroke-width="0.8"/>',
        f'  <rect x="277" y="401" width="21" height="34" fill="#202326" stroke="#111" stroke-width="0.8"/>',
        f'  <rect x="304" y="401" width="21" height="34" fill="#202326" stroke="#111" stroke-width="0.8"/>',
        f'  <rect x="340" y="330" width="58" height="118" fill="#181A1C" stroke="#35383C" stroke-width="1.2"/>',
        f'  <rect x="347" y="337" width="44" height="17" fill="url(#c5-glass)" stroke="#111" stroke-width="1"/>',
        f'  <rect class="room-light" x="348" y="338" width="42" height="15" fill="url(#c5-warm)"/>',
        f'  <rect x="347" y="359" width="44" height="63" fill="url(#c5-glass)" stroke="#111" stroke-width="1"/>',
        f'  <rect class="room-light" x="348" y="360" width="42" height="61" fill="url(#c5-warm)"/>',
        f'  <rect x="406" y="330" width="206" height="100" fill="url(#c5-glass)" stroke="#35383C" stroke-width="1.4"/>',
        f'  <rect class="room-light" x="408" y="332" width="202" height="96" fill="url(#c5-warm)"/>',
    ])
    for c in range(1, 5):
        gx = 406 + c * (206 / 5)
        parts.append(f'  <line x1="{gx:.1f}" y1="330" x2="{gx:.1f}" y2="430" stroke="#181A1C" stroke-width="2.5"/>')
    for r in range(1, 4):
        gy = 330 + r * (100 / 4)
        parts.append(f'  <line x1="406" y1="{gy:.1f}" x2="612" y2="{gy:.1f}" stroke="#181A1C" stroke-width="2.5"/>')
    parts.append(f'  <rect x="406" y="430" width="206" height="18" fill="#2A2C2F" stroke="{INK}" stroke-width="1"/>')
    parts.append("</g>")

    parts.extend([
        f'<rect x="0" y="448" width="880" height="12" fill="#8A8279" stroke="{INK}" stroke-width="1.1"/>',
        '<rect x="0" y="460" width="880" height="20" fill="#373432"/>',
        '<rect class="dusk-shade" x="0" y="0" width="880" height="480" fill="#141C2E" pointer-events="none"/>',
        "</svg>",
    ])
    return "\n".join(parts)


def build_automated_summary(raw_rows, merged):
    years = [r["year"] for r in raw_rows]
    earliest, latest = min(years), max(years)

    biz_keywords = (
        "dairy", "café", "cafe", "grocer", "supply", "shop", "store", "school",
        "academy", "seminary", "hotel", "inn", "tavern", "merchant", "tailor",
        "draper", "baker", "butcher", "chemist", "bank", "office", "works", "co."
    )
    personal_trades = []
    businesses = []

    for m in merged:
        name_l = m["name"].lower()
        trade_l = m["trade"].lower()
        era = f"{m['first_year']}" if m["first_year"] == m["last_year"] else f"{m['first_year']}–{m['last_year']}"

        if name_l == "void" or trade_l == "void":
            continue

        is_biz = any(k in name_l or k in trade_l for k in biz_keywords)
        if is_biz and m["trade"] not in ("Gas Works",):
            label = m["name"]
            if m["trade"] and m["trade"].lower() not in name_l:
                label = f"{m['name']} ({m['trade']})"
            businesses.append(f"{label} ({era})")
        elif m["trade"] and m["trade"] not in ("Wm. Bolton", "Hoare G. Wishart"):
            if m["trade"] not in personal_trades:
                personal_trades.append(m["trade"])

    parts = [
        f"Recorded across {len(raw_rows)} Newport street directory entries from {earliest} to {latest}, "
        f"covering {len(merged)} distinct tenant and household periods."
    ]
    if personal_trades:
        parts.append(
            "Early and mid-period occupants included private residents alongside trades and professions such as "
            + ", ".join(personal_trades[:-1])
            + (f", and {personal_trades[-1]}" if len(personal_trades) > 1 else personal_trades[0])
            + "."
        )
    if businesses:
        parts.append(
            "Commercial and retail businesses later operated from the premises, including "
            + "; ".join(businesses)
            + "."
        )
    return " ".join(parts)


def main():
    raw_rows, merged, neighbours = extract_all_context()
    svg_str = build_clytha_5_svg()
    qr_svg = make_qr_svg("https://newportcornucopia.co.uk")

    years = [r["year"] for r in raw_rows]
    earliest, latest = min(years), max(years)
    auto_summary = build_automated_summary(raw_rows, merged)

    # Longest-standing occupant (by year span)
    longest = max(merged, key=lambda m: (m["last_year"] - m["first_year"], m["first_year"]))
    longest_span = f"{longest['first_year']}–{longest['last_year']}" if longest["first_year"] != longest["last_year"] else str(longest["first_year"])

    # Neighbour snapshots for 3 milestone years
    neigh_rows = []
    for yr in (1895, 1938, 1971):
        n3 = ", ".join(neighbours.get(("3", yr), [])) or "—"
        n7 = ", ".join(neighbours.get(("7", yr), [])) or "—"
        neigh_rows.append(
            f'        <div class="neigh-card"><span class="neigh-yr">{yr}</span>'
            f'<div><strong>No. 3:</strong> {html_lib.escape(n3)}<br/><strong>No. 7:</strong> {html_lib.escape(n7)}</div></div>'
        )

    dir_items = []
    for m in merged:
        era = f"{m['first_year']}" if m["first_year"] == m["last_year"] else f"{m['first_year']} – {m['last_year']}"
        name = html_lib.escape(m["name"])
        trade = html_lib.escape(m["trade"])
        bname = html_lib.escape(m["building_name"])
        extra = f" &mdash; {trade}" if trade else (f" &mdash; {bname}" if bname else "")
        badges = ""
        if m.get("family_handoff"):
            badges += ' <span class="badge-fam">Family continuity</span>'
        dir_items.append(
            f'          <li><span class="d-era">{era}</span>'
            f'<span class="d-main"><strong>{name}</strong><span class="d-role">{extra}</span>{badges}</span></li>'
        )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>5 Clytha Park Road — Newport Street Directory</title>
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
    .dusk-shade {{ opacity: 0.22; }}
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
    .era-seg-res {{ width: 54%; background: #4a78b5; }}
    .era-seg-void {{ width: 4%; background: #646c7a; }}
    .era-seg-biz {{ width: 42%; background: #d4a64a; }}
    .era-legend {{ display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 0.4rem; font-size: 0.75rem; color: var(--muted); }}
    .era-dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }}

    .dir-list {{ list-style: none; margin: 0; padding: 0; columns: 2; column-gap: 1.65rem; }}
    @media (max-width: 680px) {{ .dir-list {{ columns: 1; }} }}
    .dir-list li {{ display: flex; gap: 0.5rem; align-items: baseline; font-size: 0.83rem; padding: 0.25rem 0; border-bottom: 1px solid rgba(255,255,255,0.06); break-inside: avoid; }}
    .d-era {{ flex: 0 0 82px; font-size: 0.75rem; font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }}
    .d-main {{ flex: 1; min-width: 0; }}
    .d-role {{ color: var(--muted); font-style: italic; }}
    .badge-fam {{ display: inline-block; margin-left: 4px; font-size: 0.68rem; font-weight: 700; color: #111622; background: var(--gold); padding: 0.05rem 0.35rem; border-radius: 3px; vertical-align: middle; }}
    .d-mig {{ display: block; font-size: 0.74rem; color: #8fb4e8; margin-top: 1px; }}

    .neigh-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.75rem; }}
    @media (max-width: 720px) {{ .neigh-grid {{ grid-template-columns: 1fr; }} }}
    .neigh-card {{ background: rgba(15, 20, 30, 0.45); border: 1px solid var(--border); border-radius: 6px; padding: 0.55rem 0.75rem; font-size: 0.8rem; }}
    .neigh-yr {{ display: inline-block; font-size: 0.72rem; font-weight: 700; color: var(--accent); margin-bottom: 0.2rem; }}

    .site-footer {{ margin-top: 0.75rem; font-size: 0.82rem; color: var(--muted); display: flex; justify-content: space-between; align-items: center; gap: 1rem; }}
    .qr-wrap {{ display: flex; align-items: center; gap: 0.5rem; }}
    .qr-svg {{ width: 42px; height: 42px; background: #fff; padding: 2px; border-radius: 3px; }}

    @page {{ size: A4 portrait; margin: 8mm 11mm; }}
    @media print {{
      body {{ background: #ffffff !important; color: #1f1c18 !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
      .dossier {{ max-width: 100%; padding: 0; }}
      .actions {{ display: none !important; }}
      .top-bar {{ margin-bottom: 5px; border-bottom: 1.5px solid #2b2825; padding-bottom: 4px; }}
      .eyebrow {{ color: #1e467a; font-size: 8pt; margin-bottom: 1px; }}
      h1 {{ font-size: 18pt; color: #1f1c18; }}
      .subtitle {{ color: #5a534c; font-size: 8.8pt; }}
      .hero-frame {{ background: transparent !important; border: 1px solid #c9c0b1; border-radius: 4px; margin-bottom: 6px; display: block; }}
      .hero-frame svg {{ display: block; width: 100%; max-width: 100%; max-height: 76mm; }}
      .dusk-sky, .dusk-shade, .room-light {{ opacity: 0 !important; }}
      .stats-strip {{ gap: 6px; margin-bottom: 6px; }}
      .stat-box {{ background: #fcfaf5 !important; border: 1px solid #d5ccb9; padding: 4px 7px; border-radius: 4px; }}
      .stat-label {{ font-size: 6.5pt; color: #5a534c; }}
      .stat-val {{ font-size: 8pt; color: #1f1c18; }}
      .panel {{ background: #fcfaf5 !important; border: 1px solid #d5ccb9; border-top: 2px solid #1e467a; border-radius: 4px; padding: 5px 8px; margin-bottom: 5px; }}
      .panel h2 {{ color: #1e467a; font-size: 9pt; margin-bottom: 3px; }}
      .summary-text {{ color: #2b2825; font-size: 7.7pt; line-height: 1.32; margin-bottom: 4px; }}
      .era-bar {{ height: 6px; border-color: #c9c0b1; }}
      .era-legend {{ font-size: 6.8pt; color: #5a534c; margin-top: 2px; }}
      .dir-list {{ columns: 2; column-gap: 12px; }}
      .dir-list li {{ font-size: 7pt; padding: 1px 0; border-bottom: 1px solid #e6dfd1; break-inside: avoid; }}
      .d-era {{ flex: 0 0 60px; font-size: 6.7pt; color: #1e467a; }}
      .d-role {{ color: #5a534c; }}
      .badge-fam {{ font-size: 6pt; padding: 0 3px; background: #e8c973; }}
      .d-mig {{ font-size: 6.4pt; color: #1e467a; }}
      .neigh-grid {{ gap: 6px; }}
      .neigh-card {{ background: #f5f2ea !important; border-color: #d5ccb9; padding: 3px 6px; font-size: 6.9pt; }}
      .neigh-yr {{ font-size: 6.7pt; color: #1e467a; margin-bottom: 1px; }}
      .site-footer {{ margin-top: 4px; font-size: 7.2pt; color: #5a534c; }}
      .qr-svg {{ width: 32px; height: 32px; border: 1px solid #d5ccb9; }}
    }}
  </style>
</head>
<body>
  <main class="dossier">
    <header class="top-bar">
      <div>
        <p class="eyebrow">NEWPORT STREET DIRECTORY</p>
        <h1>5 Clytha Park Road</h1>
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
        <span class="stat-label">Character Shift</span>
        <span class="stat-val">Residential &rarr; Food &amp; Hospitality</span>
      </div>
    </div>

    <section class="panel">
      <h2>Directory Summary</h2>
      <p class="summary-text">{html_lib.escape(auto_summary)}</p>
      <div class="era-bar" aria-label="Property character timeline">
        <span class="era-seg-res" title="Residential &amp; Professional (1876–1927)"></span>
        <span class="era-seg-void" title="Void (1905)"></span>
        <span class="era-seg-biz" title="Commercial, Dairy &amp; Café (1936–1971)"></span>
      </div>
      <div class="era-legend">
        <span><i class="era-dot" style="background:#4a78b5"></i>1876–1927: Residential &amp; Professional</span>
        <span><i class="era-dot" style="background:#d4a64a"></i>1936–1971: Farm Supply, Dairy, Grocer &amp; Caf&eacute;</span>
      </div>
    </section>

    <section class="panel">
      <h2>Chronological Tenant &amp; Occupant Record ({earliest} &ndash; {latest})</h2>
      <ol class="dir-list">
{chr(10).join(dir_items)}
      </ol>
    </section>

    <section class="panel">
      <h2>Next-Door Neighbours (Nos. 3 &amp; 7 Clytha Park Road)</h2>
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

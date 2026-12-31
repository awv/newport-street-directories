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
OUT_HTML = os.path.join(EXP_DIR, "html", "clifton_place_3_dossier.html")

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


def extract_clifton_3():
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
            bname = clean_str(row.get("building_name"))

            if st == "clifton place" and hn == "3":
                # Clean known OCR quirks in 3 Clifton Place
                if name == "William Cudle":
                    name = "William Cadle"
                if name == "Jones Wyndham":
                    name = "Wyndham Jones"
                if "hawthorne" in trade.lower():
                    name = "Joseph Hawthorne Wallis"
                    trade = "Architect and Surveyor"
                if "st. faith's" in name.lower():
                    bname = "St. Faith's"
                    name = "Miss A. E. Davies"
                rows_target.append({
                    "year": yr,
                    "name": name,
                    "surname": sn.lower() if sn else "",
                    "trade": trade,
                    "building_name": bname,
                })
            elif st == "clifton place" and hn in ("2", "4"):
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
            # Merge Joseph H. Wallis & Joseph Hawthorne Wallis
            if "wallis" in key and "wallis" in m["_key"] and (r["year"] - m["last_year"]) <= 5:
                match = m
                break
        if match:
            match["last_year"] = max(match["last_year"], r["year"])
            if len(r["name"]) > len(match["name"]):
                match["name"] = r["name"]
            if r["trade"] and len(r["trade"]) > len(match["trade"]):
                match["trade"] = r["trade"]
            if r["building_name"] and not match["building_name"]:
                match["building_name"] = r["building_name"]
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

    # Family continuity detection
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
    return svg_txt.replace("<svg ", '<svg class="qr-svg" ', 1)


def build_clifton_3_svg():
    # Wide 880x480 landscape elevation:
    # Left neighbour (No. 2) x=0..220, No. 3 x=220..660 (width 440, 3 bays), Right neighbour (No. 4) x=660..880
    INK = "#2A2723"
    STUCCO = "#EBE3D2"
    NEIGHBOUR = "#DDD6C7"
    SAGE = "#9FB3A2"
    SAGE_DARK = "#6F8573"
    IRON = "#222426"
    STONE_WALL = "#7C6E67"
    GLASS_TOP = "#6E8292"
    GLASS_BOT = "#2B3640"

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 480" width="880" height="480" id="clifton-3-svg">',
        f"""  <defs>
    <linearGradient id="cp3-daySky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#DCE7F0"/>
      <stop offset="100%" stop-color="#F5F2EB"/>
    </linearGradient>
    <linearGradient id="cp3-duskSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#192338"/>
      <stop offset="65%" stop-color="#3B4566"/>
      <stop offset="100%" stop-color="#8C6B6E"/>
    </linearGradient>
    <linearGradient id="cp3-glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{GLASS_TOP}"/>
      <stop offset="100%" stop-color="{GLASS_BOT}"/>
    </linearGradient>
    <radialGradient id="cp3-warm" cx="50%" cy="55%" r="65%">
      <stop offset="0%" stop-color="#FFF2BD"/>
      <stop offset="55%" stop-color="#F7C45F"/>
      <stop offset="100%" stop-color="#C97D2E"/>
    </radialGradient>
  </defs>""",
        '<rect x="0" y="0" width="880" height="480" fill="url(#cp3-daySky)"/>',
        '<rect class="dusk-sky" x="0" y="0" width="880" height="480" fill="url(#cp3-duskSky)"/>',
        # Chimney stacks & pots
        f'<rect x="212" y="14" width="38" height="36" fill="#E3DAC8" stroke="{INK}" stroke-width="1.1"/>',
        f'<rect x="218" y="4" width="8" height="10" fill="#C9A882" stroke="{INK}" stroke-width="0.9"/>',
        f'<rect x="234" y="4" width="8" height="10" fill="#C9A882" stroke="{INK}" stroke-width="0.9"/>',
        f'<rect x="630" y="12" width="42" height="38" fill="#E3DAC8" stroke="{INK}" stroke-width="1.1"/>',
        f'<rect x="636" y="2" width="8" height="10" fill="#C9A882" stroke="{INK}" stroke-width="0.9"/>',
        f'<rect x="654" y="2" width="8" height="10" fill="#C9A882" stroke="{INK}" stroke-width="0.9"/>',
        # Left neighbour (No. 2, muted context x=0..220)
        '<g opacity="0.65">',
        f'  <rect x="0" y="56" width="220" height="352" fill="{NEIGHBOUR}" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="0" y="48" width="220" height="10" fill="#32302D"/>',
        f'  <rect x="44" y="84" width="48" height="62" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="136" y="84" width="48" height="62" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="34" y="176" width="66" height="82" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="136" y="184" width="48" height="66" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="44" y="294" width="48" height="84" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="140" y="302" width="42" height="106" fill="{SAGE}" stroke="{INK}" stroke-width="1"/>',
        '</g>',
        # Right neighbour (No. 4, muted context x=660..880)
        '<g opacity="0.65">',
        f'  <rect x="660" y="56" width="220" height="352" fill="{NEIGHBOUR}" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="660" y="48" width="220" height="10" fill="#32302D"/>',
        f'  <rect x="694" y="84" width="48" height="62" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="786" y="84" width="48" height="62" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="694" y="184" width="48" height="66" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="774" y="176" width="70" height="82" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        f'  <rect x="696" y="302" width="42" height="106" fill="{SAGE}" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="786" y="294" width="48" height="84" fill="#52606D" stroke="{SAGE_DARK}" stroke-width="2"/>',
        '</g>',
        # Main No. 3 Stucco Facade (centered x=220..660, 3 bays)
        '<g class="house-group">',
        f'  <rect x="220" y="56" width="440" height="352" fill="{STUCCO}" stroke="{INK}" stroke-width="1.5"/>',
        # Eaves fascia & corbel brackets
        f'  <rect x="218" y="48" width="444" height="10" fill="#2A2825" stroke="{INK}" stroke-width="1.1"/>',
        # Downpipes left & right
        f'  <rect x="221" y="58" width="5" height="350" fill="#2D2F31"/>',
        f'  <rect x="654" y="58" width="5" height="350" fill="#2D2F31"/>',
    ]

    for bx in range(232, 655, 42):
        parts.append(f'  <rect x="{bx}" y="58" width="6" height="6" fill="#2A2825"/>')

    def sage_sash(cx, y, w=50, h=64, soft=False):
        x = cx - w / 2
        cls = "room-light room-light--soft" if soft else "room-light"
        s = [
            f'  <rect x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" fill="{SAGE}" stroke="{INK}" stroke-width="1.1"/>',
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#cp3-glass)" stroke="{SAGE_DARK}" stroke-width="1"/>',
            f'  <rect class="{cls}" x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" fill="url(#cp3-warm)"/>',
            f'  <line x1="{x}" y1="{y+h*0.5}" x2="{x+w}" y2="{y+h*0.5}" stroke="{SAGE}" stroke-width="3"/>',
        ]
        for f in (0.33, 0.67):
            s.append(f'  <line x1="{x+w*f}" y1="{y}" x2="{x+w*f}" y2="{y+h}" stroke="{SAGE}" stroke-width="1.4"/>')
        for f in (0.25, 0.75):
            s.append(f'  <line x1="{x}" y1="{y+h*f}" x2="{x+w}" y2="{y+h*f}" stroke="{SAGE}" stroke-width="1.4"/>')
        s.append(f'  <rect x="{x-5}" y="{y+h+2}" width="{w+10}" height="5" fill="#D5CCB9" stroke="{INK}" stroke-width="0.9"/>')
        return "\n".join(s)

    # Top floor (3 sash windows: bays at x=300, 440, 580)
    parts.append(sage_sash(300, 84, w=48, h=60, soft=True))
    parts.append(sage_sash(440, 84, w=48, h=60, soft=True))
    parts.append(sage_sash(580, 84, w=48, h=60, soft=True))

    # 1st floor Left: Projecting Canted Bay Window (cx=300, y=166..258)
    parts.extend([
        # Bay cornice & base corbel
        f'  <polygon points="248,166 352,166 344,158 256,158" fill="#46433E" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="252" y="166" width="96" height="90" fill="{SAGE}" stroke="{INK}" stroke-width="1.2"/>',
        f'  <polygon points="252,256 348,256 340,268 260,268" fill="#D5CCB9" stroke="{INK}" stroke-width="1"/>',
        # Center bay pane + side angled panes
        f'  <rect x="257" y="172" width="16" height="78" fill="url(#cp3-glass)" stroke="{SAGE_DARK}" stroke-width="1"/>',
        f'  <rect class="room-light" x="258" y="173" width="14" height="76" fill="url(#cp3-warm)"/>',
        f'  <rect x="278" y="172" width="44" height="78" fill="url(#cp3-glass)" stroke="{SAGE_DARK}" stroke-width="1"/>',
        f'  <rect class="room-light" x="279" y="173" width="42" height="76" fill="url(#cp3-warm)"/>',
        f'  <line x1="278" y1="211" x2="322" y2="211" stroke="{SAGE}" stroke-width="2.5"/>',
        f'  <line x1="300" y1="172" x2="300" y2="250" stroke="{SAGE}" stroke-width="1.4"/>',
        f'  <rect x="327" y="172" width="16" height="78" fill="url(#cp3-glass)" stroke="{SAGE_DARK}" stroke-width="1"/>',
        f'  <rect class="room-light" x="328" y="173" width="14" height="76" fill="url(#cp3-warm)"/>',
    ])

    # 1st floor Center (shorter sash) & Right (tall sash)
    parts.append(sage_sash(440, 188, w=46, h=60))
    parts.append(sage_sash(580, 174, w=54, h=82))

    # Ground floor Left & Right tall sash windows
    parts.append(sage_sash(300, 294, w=52, h=86))
    parts.append(sage_sash(580, 294, w=52, h=86))

    # Ground floor Center: Ornate Wrought-Iron Porch Canopy & Sage-Green Door (cx=440)
    parts.extend([
        # Pitched porch canopy roof
        f'  <polygon points="396,294 484,294 468,280 412,280" fill="#2A2C2E" stroke="{INK}" stroke-width="1.2"/>',
        # Iron filigree porch posts
        f'  <rect x="402" y="294" width="6" height="114" fill="none" stroke="{IRON}" stroke-width="1.6"/>',
        f'  <rect x="472" y="294" width="6" height="114" fill="none" stroke="{IRON}" stroke-width="1.6"/>',
        # Door frame & fanlight
        f'  <rect x="414" y="302" width="52" height="106" fill="#E3DAC8" stroke="{INK}" stroke-width="1"/>',
        f'  <rect x="418" y="305" width="44" height="12" fill="url(#cp3-glass)" stroke="{INK}" stroke-width="0.9"/>',
        f'  <rect class="room-light" x="419" y="306" width="42" height="10" fill="url(#cp3-warm)"/>',
        # Sage-green 4-panel door
        f'  <rect x="418" y="317" width="44" height="91" fill="{SAGE}" stroke="{INK}" stroke-width="1.2"/>',
        f'  <rect x="424" y="325" width="13" height="32" fill="{SAGE}" stroke="{SAGE_DARK}" stroke-width="1.1"/>',
        f'  <rect x="443" y="325" width="13" height="32" fill="{SAGE}" stroke="{SAGE_DARK}" stroke-width="1.1"/>',
        f'  <rect x="424" y="365" width="13" height="32" fill="{SAGE}" stroke="{SAGE_DARK}" stroke-width="1.1"/>',
        f'  <rect x="443" y="365" width="13" height="32" fill="{SAGE}" stroke="{SAGE_DARK}" stroke-width="1.1"/>',
        f'  <rect x="435" y="360" width="10" height="3.5" fill="#C9A64B"/>',
    ])
    parts.append("</g>")

    # Front Garden: Lawn (left), Stone Path (center), Slate Bed (right) & Low Stone Walls
    parts.extend([
        f'<rect x="0" y="408" width="880" height="72" fill="#637E49"/>',
        # Stone path leading from door
        f'<polygon points="410,408 470,408 492,480 388,480" fill="#8E8983" stroke="{INK}" stroke-width="1"/>',
        # Right slate-chipping garden bed
        f'<polygon points="472,414 648,414 648,468 490,468" fill="#514E52" stroke="#9B7E5E" stroke-width="1.5"/>',
        # Low stone garden walls on left & right boundaries
        f'<rect x="210" y="378" width="14" height="102" fill="{STONE_WALL}" stroke="{INK}" stroke-width="1.1"/>',
        f'<rect x="654" y="366" width="226" height="44" fill="{STONE_WALL}" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="650" y="362" width="230" height="6" fill="#5B524D" stroke="{INK}" stroke-width="1"/>',
        '<rect class="dusk-shade" x="0" y="0" width="880" height="480" fill="#141C2E" pointer-events="none"/>',
        "</svg>",
    ])
    return "\n".join(parts)


def build_automated_summary(raw_rows, merged):
    years = [r["year"] for r in raw_rows]
    earliest, latest = min(years), max(years)

    personal_trades = []
    special_notes = []
    building_names = []

    for m in merged:
        if m["building_name"] and m["building_name"] not in building_names:
            building_names.append(m["building_name"])
        if m["name"].lower() == "void" or m["trade"].lower() == "void":
            continue
        tr = m["trade"]
        if tr and tr not in ("Homestead",):
            if "school" in tr.lower():
                era = f"{m['first_year']}" if m["first_year"] == m["last_year"] else f"{m['first_year']}–{m['last_year']}"
                special_notes.append(f"{m['name']} ({tr}, {era})")
            elif tr not in personal_trades:
                personal_trades.append(tr)

    parts = [
        f"Recorded across {len(raw_rows)} Newport street directory entries from {earliest} to {latest}, "
        f"covering {len(merged)} distinct tenant and household periods."
    ]
    if building_names:
        parts.append(
            "In early-to-mid twentieth-century directories the house was also named "
            + ", ".join(building_names[:-1])
            + (f", and {building_names[-1]}" if len(building_names) > 1 else building_names[0])
            + "."
        )
    if personal_trades:
        parts.append(
            "Occupants included private residents alongside professions and trades such as "
            + ", ".join(personal_trades[:-1])
            + (f", and {personal_trades[-1]}" if len(personal_trades) > 1 else personal_trades[0])
            + "."
        )
    if special_notes:
        parts.append("Later educational use is recorded under " + "; ".join(special_notes) + ".")
    return " ".join(parts)


def main():
    raw_rows, merged, neighbours = extract_clifton_3()
    svg_str = build_clifton_3_svg()
    qr_svg = make_qr_svg("https://newportcornucopia.co.uk")

    years = [r["year"] for r in raw_rows]
    earliest, latest = min(years), max(years)
    auto_summary = build_automated_summary(raw_rows, merged)

    longest = max(merged, key=lambda m: (m["last_year"] - m["first_year"], m["first_year"]))
    longest_span = f"{longest['first_year']}–{longest['last_year']}" if longest["first_year"] != longest["last_year"] else str(longest["first_year"])

    neigh_rows = []
    for yr in (1895, 1924, 1950):
        n2 = ", ".join(neighbours.get(("2", yr), [])) or "—"
        n4 = ", ".join(neighbours.get(("4", yr), [])) or "—"
        neigh_rows.append(
            f'        <div class="neigh-card"><span class="neigh-yr">{yr}</span>'
            f'<div><strong>No. 2:</strong> {html_lib.escape(n2)}<br/><strong>No. 4:</strong> {html_lib.escape(n4)}</div></div>'
        )

    dir_items = []
    for m in merged:
        era = f"{m['first_year']}" if m["first_year"] == m["last_year"] else f"{m['first_year']} – {m['last_year']}"
        name = html_lib.escape(m["name"])
        trade = html_lib.escape(m["trade"])
        bname = html_lib.escape(m["building_name"])
        bits = [b for b in (bname, trade) if b and b.lower() != "homestead"]
        extra = f" &mdash; {' · '.join(bits)}" if bits else ""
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
  <title>3 Clifton Place — Newport Street Directory</title>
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
    .era-seg-prof {{ width: 25%; background: #4a78b5; }}
    .era-seg-res {{ width: 55%; background: #6b9b7e; }}
    .era-seg-edu {{ width: 20%; background: #d4a64a; }}
    .era-legend {{ display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 0.4rem; font-size: 0.75rem; color: var(--muted); }}
    .era-dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }}

    .dir-list {{ list-style: none; margin: 0; padding: 0; columns: 2; column-gap: 1.65rem; }}
    @media (max-width: 680px) {{ .dir-list {{ columns: 1; }} }}
    .dir-list li {{ display: flex; gap: 0.5rem; align-items: baseline; font-size: 0.83rem; padding: 0.25rem 0; border-bottom: 1px solid rgba(255,255,255,0.06); break-inside: avoid; }}
    .d-era {{ flex: 0 0 82px; font-size: 0.75rem; font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }}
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
        <h1>3 Clifton Place</h1>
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
        <span class="stat-label">Recorded House Names</span>
        <span class="stat-val">Lamorna &middot; St. Faith&rsquo;s &middot; The Homestead</span>
      </div>
    </div>

    <section class="panel">
      <h2>Directory Summary</h2>
      <p class="summary-text">{html_lib.escape(auto_summary)}</p>
      <div class="era-bar" aria-label="Property character timeline">
        <span class="era-seg-prof" title="Accountants, Architect &amp; JP (1858–1887)"></span>
        <span class="era-seg-res" title="Private Residences (1890–1946)"></span>
        <span class="era-seg-edu" title="Commercial School &amp; Later Residence (1950–1971)"></span>
      </div>
      <div class="era-legend">
        <span><i class="era-dot" style="background:#4a78b5"></i>1858–1887: Professionals &amp; JP</span>
        <span><i class="era-dot" style="background:#6b9b7e"></i>1890–1946: Private Residences</span>
        <span><i class="era-dot" style="background:#d4a64a"></i>1950–1971: Commercial School &amp; Residence</span>
      </div>
    </section>

    <section class="panel">
      <h2>Chronological Tenant &amp; Occupant Record ({earliest} &ndash; {latest})</h2>
      <ol class="dir-list">
{chr(10).join(dir_items)}
      </ol>
    </section>

    <section class="panel">
      <h2>Next-Door Neighbours (Nos. 2 &amp; 4 Clifton Place)</h2>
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

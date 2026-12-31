import html as html_lib
import json
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
EXP_DIR = os.path.dirname(SCRIPT_DIR)
VICTORIA_PLACE_DIR = "/Users/robgale/Documents/Victoria Place"
SOUTH_SVG_PATH = os.path.join(VICTORIA_PLACE_DIR, "output", "victoria_place_south_elevation.svg")
HOUSES_JSON = os.path.join(VICTORIA_PLACE_DIR, "site", "data", "houses.json")
STORIES_JSON = os.path.join(VICTORIA_PLACE_DIR, "site", "data", "stories.json")
OUT_HTML = os.path.join(EXP_DIR, "html", "victoria_place_no9_dossier.html")


def crop_svg_for_house_9(svg_text):
    # No. 9 is idx=3 in South Side (MARGIN_X=70, HOUSE_W=360 -> x=1150..1510)
    # Add 45px of neighbouring terrace context on left & right
    svg_text = re.sub(
        r'viewBox="[^"]+"',
        'viewBox="1105 35 450 645"',
        svg_text,
        count=1,
    )
    svg_text = re.sub(r'\swidth="2300"\s+height="700"', ' width="450" height="645"', svg_text, count=1)
    return svg_text


def main():
    with open(SOUTH_SVG_PATH, encoding="utf-8") as f:
        svg_cropped = crop_svg_for_house_9(f.read())

    with open(HOUSES_JSON, encoding="utf-8") as f:
        houses = json.load(f)
    with open(STORIES_JSON, encoding="utf-8") as f:
        stories = json.load(f)

    h9 = houses["9"]
    s9 = stories["9"]
    story = s9["stories"][0]
    advert = story["adverts"][0]

    dir_rows = []
    for occ in h9["occupants"]:
        era = html_lib.escape(occ["era"])
        name = html_lib.escape(occ["name"])
        role = html_lib.escape(occ["role"])
        dir_rows.append(
            f'          <li><span class="d-era">{era}</span><span class="d-who"><strong>{name}</strong>'
            + (f' <span class="d-role">&mdash; {role}</span>' if role and role != "Resident" else "")
            + "</span></li>"
        )
    dir_html = "\n".join(dir_rows)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>No. 9 Victoria Place — Building Dossier | Newport Street Directory</title>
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

    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      line-height: 1.5;
    }}

    .dossier {{
      max-width: 920px;
      margin: 0 auto;
      padding: 2rem 1.5rem 3rem;
    }}

    .top-bar {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 1rem;
      flex-wrap: wrap;
      margin-bottom: 1.25rem;
    }}

    .eyebrow {{
      text-transform: uppercase;
      letter-spacing: 0.14em;
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--accent);
      margin: 0 0 0.35rem;
    }}

    h1 {{
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(1.8rem, 3.5vw, 2.5rem);
      line-height: 1.15;
      margin: 0 0 0.25rem;
    }}

    .subtitle {{
      color: var(--muted);
      font-size: 0.98rem;
      margin: 0;
    }}

    .actions {{
      display: flex;
      gap: 0.5rem;
      align-items: center;
    }}

    .btn {{
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink);
      border-radius: 6px;
      padding: 0.45rem 0.9rem;
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      transition: background 0.15s ease, border-color 0.15s ease;
    }}

    .btn:hover {{
      background: #283246;
      border-color: var(--accent);
    }}

    .btn-primary {{
      background: var(--accent);
      color: #111622;
      border-color: var(--accent);
    }}

    .btn-primary:hover {{
      background: #92b8e8;
    }}

    .hero-frame {{
      background: #10151f;
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      margin-bottom: 1.25rem;
      display: flex;
      justify-content: center;
    }}

    .hero-frame svg {{
      display: block;
      width: 100%;
      max-width: 440px;
      height: auto;
    }}

    /* Reuse interactive Dusk + room-light styles */
    .dusk-sky, .lamp-glow {{ opacity: 1; }}
    .dusk-shade {{ opacity: 0.24; }}
    .room-light {{ opacity: 0.25; transition: opacity 0.28s ease; pointer-events: none; }}
    .room-light--soft {{ opacity: 0.12; }}
    .house-group:hover .room-light {{ opacity: 0.98; }}
    .house-group:hover .room-light--soft {{ opacity: 0.68; }}

    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 3px solid var(--accent);
      border-radius: 8px;
      padding: 1.1rem 1.25rem;
      margin-bottom: 1.15rem;
    }}

    .panel h2 {{
      font-family: Georgia, "Times New Roman", serif;
      font-size: 1.08rem;
      margin: 0 0 0.6rem;
      color: var(--gold);
      letter-spacing: 0.02em;
    }}

    .context-text {{
      margin: 0;
      font-size: 0.92rem;
      color: var(--ink);
    }}

    .story-grid {{
      display: grid;
      grid-template-columns: 1.35fr 0.9fr;
      gap: 1.15rem;
      align-items: start;
    }}

    @media (max-width: 720px) {{
      .story-grid {{ grid-template-columns: 1fr; }}
    }}

    .era-pill {{
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 700;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      color: var(--accent);
      background: rgba(122, 167, 224, 0.14);
      padding: 0.12rem 0.5rem;
      border-radius: 4px;
      margin-bottom: 0.35rem;
    }}

    .story-title {{
      font-family: Georgia, "Times New Roman", serif;
      font-size: 1.12rem;
      margin: 0 0 0.45rem;
    }}

    .story-body {{
      margin: 0;
      font-size: 0.91rem;
      line-height: 1.55;
    }}

    .advert-card {{
      appearance: none;
      display: block;
      width: 100%;
      padding: 0.45rem;
      background: #f2ead9;
      border: 1px solid #cbbda2;
      border-radius: 5px;
      cursor: pointer;
      text-align: left;
    }}

    .advert-card img {{
      display: block;
      width: 100%;
      height: auto;
      border-radius: 2px;
    }}

    .advert-cap {{
      display: flex;
      justify-content: space-between;
      font-size: 0.74rem;
      font-weight: 600;
      color: #4a4238;
      margin-top: 0.3rem;
    }}

    .dir-list {{
      list-style: none;
      margin: 0;
      padding: 0;
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.4rem 1.25rem;
    }}

    @media (max-width: 680px) {{
      .dir-list {{ grid-template-columns: 1fr; }}
    }}

    .dir-list li {{
      display: flex;
      gap: 0.55rem;
      align-items: baseline;
      font-size: 0.85rem;
      padding: 0.25rem 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    }}

    .d-era {{
      flex: 0 0 84px;
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--accent);
      font-variant-numeric: tabular-nums;
    }}

    .d-role {{
      color: var(--muted);
      font-style: italic;
    }}

    dialog.advert-dialog {{
      max-width: min(92vw, 720px);
      padding: 1rem;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface);
      color: var(--ink);
    }}

    dialog.advert-dialog::backdrop {{
      background: rgba(15, 20, 30, 0.75);
    }}

    .dialog-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.65rem;
    }}

    .dialog-head h3 {{ margin: 0; font-family: Georgia, serif; font-size: 1rem; }}
    .advert-dialog img {{ display: block; width: 100%; height: auto; border-radius: 4px; }}

    /* =====================================================================
       ARCHIVAL LIGHT PAPER — SINGLE-PAGE A4 PRINT / PDF LAYOUT
       ===================================================================== */
    @page {{
      size: A4 portrait;
      margin: 11mm 13mm;
    }}

    @media print {{
      body {{
        background: #ffffff !important;
        color: #1f1c18 !important;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
      }}

      .dossier {{
        max-width: 100%;
        padding: 0;
      }}

      .actions,
      .advert-zoom-hint,
      dialog {{
        display: none !important;
      }}

      .top-bar {{
        margin-bottom: 6px;
        border-bottom: 1.5px solid #2b2825;
        padding-bottom: 5px;
      }}

      .eyebrow {{
        color: #1e467a;
        font-size: 8.5pt;
        margin-bottom: 2px;
      }}

      h1 {{
        font-size: 20pt;
        color: #1f1c18;
      }}

      .subtitle {{
        color: #5a534c;
        font-size: 9.5pt;
      }}

      .hero-frame {{
        background: #f5f2ea !important;
        border: 1px solid #c9c0b1;
        border-radius: 4px;
        margin-bottom: 8px;
      }}

      .hero-frame svg {{
        max-width: 215px;
      }}

      /* Switch SVG to bright Archival Day Ink & Wash for print */
      .dusk-sky, .dusk-shade, .lamp-glow, .room-light {{
        opacity: 0 !important;
      }}

      .panel {{
        background: #fcfaf5 !important;
        border: 1px solid #d5ccb9;
        border-top: 2.5px solid #1e467a;
        border-radius: 4px;
        padding: 7px 10px;
        margin-bottom: 7px;
        break-inside: avoid;
      }}

      .panel h2 {{
        color: #1e467a;
        font-size: 10pt;
        margin-bottom: 4px;
      }}

      .context-text,
      .story-body {{
        color: #2b2825;
        font-size: 8.4pt;
        line-height: 1.38;
      }}

      .story-grid {{
        grid-template-columns: 1.35fr 0.85fr;
        gap: 10px;
      }}

      .era-pill {{
        color: #1e467a;
        background: #e9eef5;
        font-size: 7pt;
        padding: 1px 5px;
        margin-bottom: 2px;
      }}

      .story-title {{
        font-size: 10pt;
        color: #1f1c18;
        margin-bottom: 3px;
      }}

      .advert-card {{
        padding: 4px;
        border-color: #bcae94;
      }}

      .advert-cap {{
        font-size: 7pt;
        margin-top: 2px;
      }}

      .dir-list {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 2px 14px;
      }}

      .dir-list li {{
        font-size: 7.7pt;
        padding: 1.5px 0;
        border-bottom: 1px solid #e6dfd1;
      }}

      .d-era {{
        flex: 0 0 68px;
        font-size: 7.2pt;
        color: #1e467a;
      }}

      .d-role {{
        color: #5a534c;
      }}
    }}
  </style>
</head>
<body>
  <main class="dossier">
    <header class="top-bar">
      <div>
        <p class="eyebrow">Newport Street Directory &middot; Building Dossier</p>
        <h1>No. 9 Victoria Place</h1>
        <p class="subtitle">{html_lib.escape(s9["headline"])} &middot; South Side Terrace &middot; Built 1844 (Grade II Listed)</p>
      </div>
      <div class="actions">
        <button class="btn btn-primary" type="button" onclick="window.print()">Print / Save A4 PDF</button>
      </div>
    </header>

    <div class="hero-frame" aria-label="Architectural elevation of No. 9 Victoria Place">
      {svg_cropped}
    </div>

    <section class="panel">
      <h2>Architectural &amp; Street Context</h2>
      <p class="context-text">
        Built in 1844 by Rennie Logan&mdash;contractors for Newport&rsquo;s Town Dock&mdash;on land provided by William Townshend off Stow Hill, No. 9 forms part of the Grade II listed South Side terrace. Typical of the street&rsquo;s early-Victorian design, it features a channelled stucco ground floor, Ionic-columned portico, bracketed first-floor window hoods, and an ornate wrought-iron balcony.
      </p>
    </section>

    <section class="panel">
      <h2>Featured History &amp; Archive Advertisement</h2>
      <div class="story-grid">
        <div>
          <span class="era-pill">{html_lib.escape(story["era"])}</span>
          <h3 class="story-title">{html_lib.escape(story["title"])}</h3>
          <p class="story-body">{html_lib.escape(story["body"])}</p>
        </div>
        <div>
          <button class="advert-card" type="button" id="open-advert">
            <img src="../assets/adverts/no9victoriaplace-1845.jpg" alt="{html_lib.escape(advert['caption'])}" />
            <span class="advert-cap">
              <span>{html_lib.escape(advert["caption"])}</span>
              <span class="advert-zoom-hint">Click to enlarge &nearr;</span>
            </span>
          </button>
        </div>
      </div>
    </section>

    <section class="panel">
      <h2>Chronological Directory Record (1848 &ndash; 1971)</h2>
      <ol class="dir-list">
{dir_html}
      </ol>
    </section>
  </main>

  <dialog class="advert-dialog" id="advert-dialog">
    <div class="dialog-head">
      <h3>No. 9 Victoria Place &mdash; {html_lib.escape(advert["caption"])}</h3>
      <button class="btn" type="button" id="close-advert">Close</button>
    </div>
    <img src="../assets/adverts/no9victoriaplace-1845.jpg" alt="{html_lib.escape(advert['caption'])}" />
  </dialog>

  <script>
    const dlg = document.getElementById('advert-dialog');
    document.getElementById('open-advert').addEventListener('click', () => dlg.showModal());
    document.getElementById('close-advert').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', (e) => {{ if (e.target === dlg) dlg.close(); }});
  </script>
</body>
</html>
"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Wrote {OUT_HTML} ({os.path.getsize(OUT_HTML):,} bytes)")


if __name__ == "__main__":
    main()

import os
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

EXP_DIR = "/Users/robgale/Documents/Newport Street Directory Project/dossiers_experiment"
OUT_DIR = os.path.join(EXP_DIR, "share")
SCRATCH = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch/debug"
os.makedirs(OUT_DIR, exist_ok=True)

CASES = [
    {
        "slug": "4-blewitt-street",
        "out": "4_blewitt_street_concept_facebook.png",
        "sv": "/Users/robgale/.gemini/antigravity/brain/614f6a5e-2605-46e1-be0d-900b666605b8/.user_uploaded/media_1796658827254_6e49549f.jpg",
        "web": os.path.join(SCRATCH, "blewitt4_web.png"),
        "pdf": os.path.join(EXP_DIR, "pdf", "blewitt_street_4_dossier.pdf"),
        "caption": "Example: 4 Blewitt Street, Newport · 36 directory entries (1862–1971) · A Newport Cornucopia Project",
    },
    {
        "slug": "3-clifton-place",
        "out": "3_clifton_place_concept_facebook.png",
        "sv": "/Users/robgale/.gemini/antigravity/brain/614f6a5e-2605-46e1-be0d-900b666605b8/.user_uploaded/media_1796658444255_b65f11bf.jpg",
        "web": os.path.join(SCRATCH, "clifton3_web.png"),
        "pdf": os.path.join(EXP_DIR, "pdf", "clifton_place_3_dossier.pdf"),
        "caption": "Example: 3 Clifton Place, Newport · 40 directory entries (1858–1971) · A Newport Cornucopia Project",
    },
    {
        "slug": "5-clytha-park-road",
        "out": "5_clytha_park_road_concept_facebook.png",
        "sv": "/Users/robgale/.gemini/antigravity/brain/614f6a5e-2605-46e1-be0d-900b666605b8/.user_uploaded/media_1796656303124_3e656d49.jpg",
        "web": os.path.join(SCRATCH, "clytha5_full_web.png"),
        "pdf": os.path.join(EXP_DIR, "pdf", "clytha_park_5_dossier.pdf"),
        "caption": "Example: 5 Clytha Park Road, Newport · 33 directory entries (1876–1971) · A Newport Cornucopia Project",
    },
]


def render_pdf_page1(pdf_path, out_png):
    subprocess.run(
        ["sips", "-s", "format", "png", pdf_path, "--out", out_png],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def round_corners(im, radius):
    im = im.convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width, im.height], radius=radius, fill=255)
    im.putalpha(mask)
    return im


def paste_with_shadow(canvas, fg, pos, radius=14, shadow_alpha=150, blur=18):
    x, y = pos
    fg_r = round_corners(fg, radius)
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [x, y + 8, x + fg_r.width, y + 8 + fg_r.height],
        radius=radius,
        fill=(0, 0, 0, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas = Image.alpha_composite(canvas, sh)
    canvas.paste(fg_r, (x, y), fg_r)
    return canvas


def wrap_browser_chrome(content_im, url):
    cw, ch = content_im.size
    bar_h = 38
    win = Image.new("RGBA", (cw, ch + bar_h), (30, 35, 46, 255))
    win.paste(content_im, (0, bar_h))
    d = ImageDraw.Draw(win)
    d.line([(0, bar_h - 1), (cw, bar_h - 1)], fill=(52, 60, 76, 255), width=1)
    for idx, col in enumerate([(255, 95, 86, 255), (255, 189, 46, 255), (39, 201, 63, 255)]):
        cx = 18 + idx * 18
        cy = bar_h // 2
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=col)
    pw, ph = 340, 22
    px0, py0 = (cw - pw) // 2, (bar_h - ph) // 2
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=7, fill=(20, 24, 34, 255), outline=(56, 65, 82, 255))
    try:
        f_url = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 12)
    except Exception:
        f_url = ImageFont.load_default()
    bb = d.textbbox((0, 0), url, font=f_url)
    d.text(((cw - (bb[2] - bb[0])) // 2, py0 + 4), url, fill=(195, 205, 220, 255), font=f_url)
    return win


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def build_graphic(case):
    pdf_png = os.path.join(SCRATCH, f"{case['slug']}_pdf_p1.png")
    render_pdf_page1(case["pdf"], pdf_png)

    W, H = 1800, 1120
    canvas = Image.new("RGBA", (W, H), (18, 23, 34, 255))
    draw = ImageDraw.Draw(canvas)

    f_eyebrow = load_font("/System/Library/Fonts/SFNS.ttf", 18)
    f_title = load_font("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", 48)
    f_sub = load_font("/System/Library/Fonts/SFNS.ttf", 22)
    f_label = load_font("/System/Library/Fonts/SFNS.ttf", 16)

    draw.text((72, 48), "NEWPORT STREET DIRECTORY · CONCEPT PREVIEW", fill=(122, 167, 224, 255), font=f_eyebrow)
    draw.text((72, 78), "Every House Has a History", fill=(236, 238, 242, 255), font=f_title)
    draw.text(
        (72, 140),
        "From a Street View photo & 1848–1971 directories to an interactive web dossier and 1-page printable PDF.",
        fill=(166, 176, 195, 255),
        font=f_sub,
    )

    # 1. Left: Street View Photo (fit nicely within max height 540px)
    sv = Image.open(case["sv"]).convert("RGB")
    sv_w = 500
    sv_h = int(round(sv.height * (sv_w / sv.width)))
    if sv_h > 520:
        sv_h = 520
        sv_w = int(round(sv.width * (sv_h / sv.height)))
    sv = sv.resize((sv_w, sv_h), Image.Resampling.LANCZOS)
    sv_x = 72 + (500 - sv_w) // 2
    sv_y = 245
    canvas = paste_with_shadow(canvas, sv, (sv_x, sv_y), radius=12)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([sv_x, sv_y - 36, sv_x + 210, sv_y - 10], radius=6, fill=(31, 39, 54, 255), outline=(46, 56, 77, 255))
    draw.text((sv_x + 12, sv_y - 32), "1. Street View Reference", fill=(224, 189, 99, 255), font=f_label)

    # Arrow
    ax0, ay = 598, 460
    draw.line([(ax0, ay), (ax0 + 52, ay)], fill=(224, 189, 99, 255), width=4)
    draw.polygon([(ax0 + 64, ay), (ax0 + 46, ay - 11), (ax0 + 46, ay + 11)], fill=(224, 189, 99, 255))

    # 2. Center-Right: Web Dossier
    web = Image.open(case["web"]).convert("RGB")
    web_w = 580
    web_h = int(round(web.height * (web_w / web.width)))
    if web_h > 780:
        web_h = 780
        web_w = int(round(web.width * (web_h / web.height)))
    web_resized = web.resize((web_w, web_h), Image.Resampling.LANCZOS)
    web_win = wrap_browser_chrome(web_resized, f"newportcornucopia.co.uk/{case['slug']}")
    wx, wy = 684, 225
    canvas = paste_with_shadow(canvas, web_win, (wx, wy), radius=12)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([wx, wy - 36, wx + 225, wy - 10], radius=6, fill=(31, 39, 54, 255), outline=(46, 56, 77, 255))
    draw.text((wx + 12, wy - 32), "2. Interactive Web Dossier", fill=(122, 167, 224, 255), font=f_label)

    # 3. Far-Right: Overlapping 1-Page A4 PDF
    pdf_raw = Image.open(pdf_png).convert("RGBA")
    pdf_white = Image.new("RGBA", pdf_raw.size, (255, 255, 255, 255))
    pdf_im = Image.alpha_composite(pdf_white, pdf_raw).convert("RGB")
    pdf_w = 465
    pdf_h = int(round(pdf_im.height * (pdf_w / pdf_im.width)))
    pdf_im = pdf_im.resize((pdf_w, pdf_h), Image.Resampling.LANCZOS)
    px, py = 1255, 315
    canvas = paste_with_shadow(canvas, pdf_im, (px, py), radius=8, shadow_alpha=185, blur=22)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([px, py - 36, px + 230, py - 10], radius=6, fill=(31, 39, 54, 255), outline=(46, 56, 77, 255))
    draw.text((px + 12, py - 32), "3. Printable 1-Page A4 PDF", fill=(224, 189, 99, 255), font=f_label)

    draw.text((72, H - 54), case["caption"], fill=(140, 150, 170, 255), font=f_label)

    out_path = os.path.join(OUT_DIR, case["out"])
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"Saved {out_path} ({W}x{H})")


if __name__ == "__main__":
    for c in CASES:
        build_graphic(c)

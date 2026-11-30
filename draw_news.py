#!/usr/bin/env python3
"""
draw_news.py - draws entry.png: a 1024x1024 one-day world news poster for
Sunday 29 November 2026.

Everything is drawn with PIL shapes and DejaVu text: no photos, no network,
no randomness, so the same bytes come out on every run.

Layout, top to bottom:
  banner / masthead + summary / six-number stat strip / region bar /
  10 featured cards (2 x 5) with a mini-visual each / 12 more stories /
  dates to watch / DATE CHECK footer.
"""

import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 12                     # outer margin
CW = W - 2 * M             # 1000 px content width

FONT_DIR = os.environ.get(
    "NEWS_FONT_DIR", "/data/data/com.termux/files/usr/share/fonts/TTF"
)
SANS = f"{FONT_DIR}/DejaVuSansCondensed.ttf"
SANS_B = f"{FONT_DIR}/DejaVuSansCondensed-Bold.ttf"
SERIF_B = f"{FONT_DIR}/DejaVuSerif-Bold.ttf"

# ---------------------------------------------------------------- palette
INK = "#0F172A"
BODY = "#111827"
MUTED = "#475569"
GREY = "#64748B"
LINE = "#CBD5E1"
PANEL = "#F8FAFC"
WASH = "#F1F5F9"

REGIONS = {
    "EUROPE": "#1D4ED8",
    "MIDDLE EAST": "#B91C1C",
    "EAST ASIA": "#0E7490",
    "S. ASIA": "#7C3AED",
    "SE ASIA": "#EA580C",
    "N. AMERICA": "#15803D",
    "OCEANIA": "#A16207",
    "S. AMERICA": "#BE185D",
    "AFRICA": "#334155",
}
STATUS = {
    "CONFIRMED": "#15803D",
    "CLAIM": "#B45309",
    "REPORTED": "#1D4ED8",
    "TODAY": "#475569",
}

# ---------------------------------------------------------------- fonts
F = {
    "banner": ImageFont.truetype(SANS_B, 11),
    "banner_r": ImageFont.truetype(SANS, 9),
    "date": ImageFont.truetype(SERIF_B, 48),
    "summary": ImageFont.truetype(SANS, 14),
    "stat_num": ImageFont.truetype(SANS_B, 22),
    "stat_lab": ImageFont.truetype(SANS, 8),
    "region": ImageFont.truetype(SANS_B, 9),
    "kicker": ImageFont.truetype(SANS_B, 9),
    "badge": ImageFont.truetype(SANS_B, 9),
    "pill": ImageFont.truetype(SANS_B, 8),
    "headline": ImageFont.truetype(SANS_B, 28),
    "body": ImageFont.truetype(SANS, 18),
    "why": ImageFont.truetype(SANS_B, 14),
    "source": ImageFont.truetype(SANS, 14),
    "section": ImageFont.truetype(SANS_B, 13),
    "also": ImageFont.truetype(SANS, 12),
    "also_num": ImageFont.truetype(SANS_B, 12),
    "next": ImageFont.truetype(SANS, 11),
    "next_b": ImageFont.truetype(SANS_B, 11),
    "next_head": ImageFont.truetype(SANS_B, 10),
    "footer": ImageFont.truetype(SANS, 10),
    "footer_b": ImageFont.truetype(SANS_B, 10),
    "viz": ImageFont.truetype(SANS_B, 6),
    "viz_r": ImageFont.truetype(SANS, 6),
    "viz_cap": ImageFont.truetype(SANS_B, 6),
}

# ---------------------------------------------------------------- helpers
warnings = []


def tw(d, text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def check_width(d, text, font, maxw, where):
    got = tw(d, text, font)
    if got > maxw:
        warnings.append(f"WIDTH {where}: {got}>{maxw} :: {text}")


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], []
    for word in words:
        cand = " ".join(cur + [word])
        if tw(d, cand, font) <= maxw or not cur:
            cur.append(word)
        else:
            lines.append(" ".join(cur))
            cur = [word]
    if cur:
        lines.append(" ".join(cur))
    return lines


def fit_one(d, text, font, maxw, where):
    """Shorten with an ellipsis if a single line would overflow."""
    if tw(d, text, font) <= maxw:
        return text
    out = text
    while out and tw(d, out + "\u2026", font) > maxw:
        out = out[:-1]
    warnings.append(f"TRUNC {where}: {text!r} -> {out!r}")
    return out + "\u2026"


def pill(d, x, y, text, fill, font):
    pad = 4
    pw = tw(d, text, font) + 2 * pad
    ph = 12
    d.rounded_rectangle([x - pw, y, x, y + ph], radius=6, fill=fill)
    d.text((x - pw / 2, y + ph / 2), text, font=font, fill="#FFFFFF", anchor="mm")
    return pw


# ---------------------------------------------------------------- content
CARDS = [
    dict(
        n=1, region="EUROPE", kicker="SPAIN \u2014 ELECTION", status="CONFIRMED",
        headline="PP wins Spain",
        body="PP 134 seats, PSOE 116, Vox 52 at 100%; PP+Vox+UPN 186, past 176.",
        why="S\u00e1nchez concedes; far right role",
        source="Reuters, The Times", viz="bars",
        viz_cap="186 OF 350",
        viz_rows=[("PP", 134), ("PSOE", 116), ("VOX", 52)], viz_max=140,
    ),
    dict(
        n=2, region="EAST ASIA", kicker="TAIPEI \u2014 ELECTION", status="CONFIRMED",
        headline="KMT keeps Taipei",
        body="KMT 11 of 22, DPP 10, IND 1; Chiang 781,312 (53.7%); nuclear yes 7,434,677.",
        why="A midterm verdict before 2028",
        source="CEC, Focus Taiwan", viz="bars",
        viz_cap="11 OF 22",
        viz_rows=[("KMT", 11), ("DPP", 10), ("IND", 1)], viz_max=11,
    ),
    dict(
        n=3, region="MIDDLE EAST", kicker="HORMUZ \u2014 WAR", status="CLAIM",
        headline="Tanker hit by a mine",
        body="Navy: tanker hit a mine east of Hormuz, caught fire; two turned back.",
        why="Oil's busiest chokepoint, now mined",
        source="Iranian navy via Mehr/Tasnim (state media)", viz="strait",
    ),
    dict(
        n=4, region="S. ASIA", kicker="AFGHANISTAN \u2014 DISASTER", status="CONFIRMED",
        headline="School blast kills 10",
        body="Asadabad, Kunar: 10 killed, 110 hurt, most children; nearby explosives depot.",
        why="Deadliest school attack this year",
        source="AP, AFP", viz="pin",
        viz_l1="10 KILLED", viz_l2="110 HURT",
    ),
    dict(
        n=5, region="SE ASIA", kicker="MYANMAR \u2014 WAR", status="CONFIRMED",
        headline="Airstrike hits a wedding",
        body="Moe Bye: 21 killed, 5 children; three days of strikes push toll past 60.",
        why="Civilians fill the casualty lists",
        source="AP, BBC", viz="pin",
        viz_l1="21 KILLED", viz_l2="5 CHILDREN",
    ),
    dict(
        n=6, region="EUROPE", kicker="KYIV \u2014 WAR", status="CONFIRMED",
        headline="140 drones hit Ukraine",
        body="101 downed or jammed, 27 sites hit; 10 civilians killed, 7 in Nizhyn.",
        why="Drone war measured in hundreds",
        source="Ukrainian Air Force, AP", viz="bars",
        viz_cap="DRONES",
        viz_rows=[("HIT", 140), ("DOWN", 101)], viz_max=140,
    ),
    dict(
        n=7, region="MIDDLE EAST", kicker="RIYADH \u2014 WAR", status="CONFIRMED",
        headline="Riyadh missile intercepted",
        body="Saudi-led coalition says it intercepted the missile; strikes back in Yemen.",
        why="Yemen war reaches the Saudi capital",
        source="Reuters, Al Jazeera", viz="shield",
    ),
    dict(
        n=8, region="MIDDLE EAST", kicker="JERUSALEM \u2014 POLITICS", status="CONFIRMED",
        headline="Netanyahu offers a deal",
        body="Eisenkot offered first term as PM in a rotation deal; talks continue.",
        why="A caretaker PM, an inconclusive vote",
        source="FT, BBC", viz="rotation",
    ),
    dict(
        n=9, region="OCEANIA", kicker="MELBOURNE \u2014 ELECTION", status="CONFIRMED",
        headline="Coalition wins Victoria",
        body="Jess Wilson, 36, first elected female premier; ABC: 50 of 88 seats.",
        why="Australia's second-biggest state flips",
        source="ABC, Xinhua", viz="progress",
        viz_cap="50 OF 88 SEATS", viz_val=50, viz_total=88,
    ),
    dict(
        n=10, region="N. AMERICA", kicker="LOS ANGELES \u2014 QUAKE", status="CONFIRMED",
        headline="M5.0 quake in Los Angeles",
        body="Off Manhattan Beach, 9:30 am; 40+ aftershocks; no major damage.",
        why="Strongest since 2014; no timetable",
        source="USGS, AP", viz="seismo",
    ),
]

ALSO = [
    (11, "EUROPE", "France GDP -0.2%; Black Friday $13.1bn \u2014 INSEE, Adobe"),
    (12, "MIDDLE EAST", "Israeli strike kills two MSF staff in Gaza \u2014 MSF"),
    (13, "EUROPE", "Switzerland votes on easing arms exports \u2014 referendum today"),
    (14, "MIDDLE EAST", "Antonelli wins Qatar GP; Russell 2nd, Piastri 3rd \u2014 Reuters, F1"),
    (15, "EUROPE", "Italy beats Spain 2-1 for 4th straight Davis Cup \u2014 Reuters, ATP"),
    (16, "SE ASIA", "Duterte faces ICC drug-war proceedings \u2014 ICC"),
    (17, "N. AMERICA", "Mike Love of the Beach Boys dies at 85"),
    (18, "EUROPE", "UK benefits agency hit by cyberattack; pensions offline \u2014 BBC"),
    (19, "AFRICA", "Algeria holds local elections; counting starts"),
    (20, "S. AMERICA", "El Ni\u00f1o floods hit Ecuador, Peru; 29 polling stations moved"),
    (21, "EAST ASIA", "M6.7 quake rocks Kamchatka, Russia"),
    (22, "EUROPE", "OPEC+ meets in Vienna; output seen unchanged \u2014 Reuters"),
]

NEXT = [
    ("SPAIN", "Coalition talks begin; Congress investiture vote follows (no date set yet)."),
    ("TAIWAN", "Electoral Commission formally announces winners, 4 Dec."),
    ("ISRAEL", "Talks continue; Eisenkot has until 6 Dec to form a government."),
    ("ABU DHABI", "F1 finale, 7 Dec, decides the title after Antonelli's win."),
    ("VICTORIA", "Wilson sworn in once the Commission declares official results."),
    ("CYBER MONDAY", "Follows Black Friday, 30 Nov; more sales figures due."),
]


# ---------------------------------------------------------------- mini-visuals
def viz_bars(d, x, y, w, h, card, c):
    d.text((x, y), card["viz_cap"], font=F["viz_cap"], fill=c)
    rows = card["viz_rows"]
    maxv = card["viz_max"]
    ry = y + 11
    rh = (h - 11) // len(rows)
    for label, val in rows:
        d.text((x, ry + 1), label, font=F["viz"], fill="#334155")
        bx = x + 24
        bw = max(2, int(val / maxv * (w - 42)))
        d.rectangle([bx, ry + 2, bx + bw, ry + rh - 4], fill=c)
        d.text((x + w, ry + 1), str(val), font=F["viz"], fill=INK, anchor="ra")
        ry += rh


def viz_strait(d, x, y, w, h, c):
    d.rectangle([x, y, x + w, y + h], fill=WASH)
    # two land masses with a channel between them
    d.polygon([(x, y), (x + 30, y), (x + 24, y + 30), (x + 12, y + 46),
               (x, y + 52)], fill="#CBD5E1")
    d.polygon([(x + w, y + 40), (x + w, y + h), (x + 30, y + h),
               (x + 40, y + h - 22), (x + 58, y + 54)], fill="#CBD5E1")
    cx, cy = x + w // 2 + 4, y + 38
    d.polygon([(cx, cy - 7), (cx - 6, cy + 5), (cx + 6, cy + 5)], fill=c)
    d.rectangle([cx - 2, cy + 5, cx + 2, cy + 9], fill=c)
    mx, my = x + 20, y + 62
    d.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=c)
    d.line([(mx, my - 6), (mx, my - 3)], fill=c, width=1)
    d.text((x + 2, y + 2), "STRAIT", font=F["viz_cap"], fill="#334155")
    d.text((x + 8, y + 68), "MINE", font=F["viz"], fill=c)
    d.text((x + w - 2, y + h - 10), "HORMUZ", font=F["viz_r"], fill="#334155", anchor="ra")


def viz_pin(d, x, y, w, h, c, l1, l2):
    cx, cy = x + w // 2, y + 26
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=c)
    d.polygon([(cx - 7, cy + 10), (cx + 7, cy + 10), (cx, cy + 26)], fill=c)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill="#FFFFFF")
    d.text((cx, y + 58), l1, font=F["viz"], fill=INK, anchor="ma")
    d.text((cx, y + 68), l2, font=F["viz_r"], fill=GREY, anchor="ma")


def viz_shield(d, x, y, w, h, c):
    cx, cy = x + w // 2, y + 36
    for r in (28, 20, 12):
        d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=c, width=3)
    d.text((cx, y + 6), "INTERCEPTED", font=F["viz_cap"], fill=c, anchor="ma")
    d.text((cx, y + 60), "RIYADH", font=F["viz"], fill=GREY, anchor="ma")


def viz_rotation(d, x, y, w, h, c):
    cx, cy = x + w // 2, y + 34
    r = 20
    d.arc([cx - r, cy - r, cx + r, cy + r], 30, 210, fill=c, width=3)
    d.arc([cx - r, cy - r, cx + r, cy + r], 210, 390, fill="#64748B", width=3)
    d.polygon([(cx + r - 2, cy - 6), (cx + r + 6, cy + 2), (cx + r - 2, cy + 10)], fill=c)
    d.polygon([(cx - r + 2, cy - 10), (cx - r - 6, cy - 2), (cx - r + 2, cy + 6)], fill="#64748B")
    d.text((cx, y + 60), "ROTATION", font=F["viz_cap"], fill=c, anchor="ma")


def viz_progress(d, x, y, w, h, card, c):
    d.text((x, y), card["viz_cap"], font=F["viz_cap"], fill=c)
    bx, by = x + 2, y + 16
    bw, bh = w - 4, 20
    d.rectangle([bx, by, bx + bw, by + bh], fill=WASH, outline=LINE)
    fillw = int(bw * card["viz_val"] / card["viz_total"])
    d.rectangle([bx, by, bx + fillw, by + bh], fill=c)
    d.text((bx + bw / 2, by + bh / 2), str(card["viz_val"]),
           font=F["viz"], fill="#FFFFFF", anchor="mm")
    d.text((x, y + 44), "OF 88", font=F["viz_r"], fill=GREY)
    d.text((x, y + 56), "VICTORIA", font=F["viz_r"], fill=GREY)


def viz_seismo(d, x, y, w, h, c):
    d.text((x, y), "M5.0", font=F["viz_cap"], fill=c)
    mid = y + 34
    pts = []
    n = 26
    for i in range(n):
        px = x + 2 + i * (w - 4) / (n - 1)
        # deterministic damped zigzag
        amp = 16 if i < 12 else max(2, 16 - (i - 12) * 2)
        py = mid + (amp if i % 2 else -amp)
        pts.append((px, py))
    d.line(pts, fill=c, width=2)
    d.line([(x, mid), (x + w, mid)], fill=LINE, width=1)
    d.text((x, y + 58), "40+ AFTERSHOCKS", font=F["viz"], fill=GREY)


def draw_viz(d, x, y, w, h, card, c):
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill="#FFFFFF", outline="#E2E8F0")
    kind = card["viz"]
    if kind == "bars":
        viz_bars(d, x + 4, y + 4, w - 8, h - 8, card, c)
    elif kind == "strait":
        viz_strait(d, x + 3, y + 3, w - 6, h - 6, c)
    elif kind == "pin":
        viz_pin(d, x, y, w, h, c, card["viz_l1"], card["viz_l2"])
    elif kind == "shield":
        viz_shield(d, x, y, w, h, c)
    elif kind == "rotation":
        viz_rotation(d, x, y, w, h, c)
    elif kind == "progress":
        viz_progress(d, x + 4, y + 4, w - 8, h - 8, card, c)
    elif kind == "seismo":
        viz_seismo(d, x + 4, y + 4, w - 8, h - 8, c)


# ---------------------------------------------------------------- card
CARD_W = (CW - 8) // 2
CARD_H = 122
HEADER_H = 18
VIZ_W = 78
TEXT_W = CARD_W - 16 - VIZ_W - 6


def draw_card(d, x, y, card):
    c = REGIONS[card["region"]]
    d.rounded_rectangle([x, y, x + CARD_W, y + CARD_H], radius=3,
                        fill=PANEL, outline=LINE, width=1)
    # header band
    d.rectangle([x + 1, y + 1, x + CARD_W - 1, y + HEADER_H], fill=c)
    # number badge
    d.rounded_rectangle([x + 5, y + 3, x + 19, y + 15], radius=2, fill="#FFFFFF")
    d.text((x + 12, y + 9), str(card["n"]), font=F["badge"], fill=c, anchor="mm")
    # kicker
    d.text((x + 23, y + 9), card["kicker"], font=F["kicker"],
           fill="#FFFFFF", anchor="lm")
    check_width(d, card["kicker"], F["kicker"], CARD_W - 23 - 70, f"card{card['n']} kicker")
    # status pill
    pill(d, x + CARD_W - 6, y + 3, card["status"], STATUS[card["status"]], F["pill"])

    tx = x + 8
    # headline (largest card text)
    d.text((tx, y + 20), card["headline"], font=F["headline"], fill=INK)
    check_width(d, card["headline"], F["headline"], TEXT_W, f"card{card['n']} headline")

    # body, exactly two lines
    lines = wrap(d, card["body"], F["body"], TEXT_W)
    if len(lines) > 2:
        warnings.append(f"BODY {card['n']} wraps to {len(lines)} lines")
    by = y + 50
    for line in lines[:2]:
        d.text((tx, by), line, font=F["body"], fill=BODY)
        by += 20

    # why it matters + source
    why = "WHY IT MATTERS: " + card["why"]
    check_width(d, why, F["why"], TEXT_W, f"card{card['n']} why")
    d.text((tx, y + 90), why, font=F["why"], fill="#334155")
    src = "Source: " + card["source"]
    check_width(d, src, F["source"], TEXT_W, f"card{card['n']} source")
    d.text((tx, y + 106), src, font=F["source"], fill=GREY)

    # mini-visual on the right
    draw_viz(d, x + CARD_W - 6 - VIZ_W, y + 22, VIZ_W, 94, card, c)


# ---------------------------------------------------------------- main
def main():
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    # 1. top banner ------------------------------------------------
    d.rectangle([0, 0, W, 18], fill=INK)
    d.text((M, 9), "THE WORLD IN ONE DAY", font=F["banner"],
           fill="#FFFFFF", anchor="lm")
    right = "22 DATED STORIES \u2022 9 REGIONS \u2022 10 FIELDS \u2022 ALL FROM SUNDAY 29 NOVEMBER 2026"
    d.text((W - M, 9), right, font=F["banner_r"], fill="#E2E8F0", anchor="rm")
    check_width(d, right, F["banner_r"], CW - 200, "banner right")

    # 2. masthead --------------------------------------------------
    date = "Sunday 29 November 2026"
    d.text((W / 2, 22), date, font=F["date"], fill=INK, anchor="ma")
    check_width(d, date, F["date"], CW, "masthead date")
    summary = ("PP wins Spain as S\u00e1nchez concedes \u00b7 Iran claims a tanker hit "
               "a mine off Hormuz \u00b7 Taiwan's final count keeps Taipei blue")
    d.text((W / 2, 78), summary, font=F["summary"], fill=MUTED, anchor="ma")
    check_width(d, summary, F["summary"], CW, "summary")
    d.line([(M, 96), (W - M, 96)], fill=INK, width=1)

    # 3. stat strip ------------------------------------------------
    stats = [
        ("781,312", "votes for Chiang Wan-an, Taipei mayor"),
        ("7,434,677", "yes votes, Taiwan nuclear referendum"),
        ("11 of 22", "mayoral posts won by the KMT"),
        ("140", "drones launched at Ukraine overnight"),
        ("101", "drones downed or jammed"),
        ("5.0", "magnitude, Los Angeles quake"),
    ]
    sy = 100
    sh = 46
    gap = 4
    bw = (CW - gap * 5) / 6
    for i, (num, lab) in enumerate(stats):
        bx = M + i * (bw + gap)
        d.rounded_rectangle([bx, sy, bx + bw, sy + sh], radius=3,
                            fill=WASH, outline="#E2E8F0")
        d.text((bx + bw / 2, sy + 2), num, font=F["stat_num"], fill=INK, anchor="ma")
        lines = wrap(d, lab, F["stat_lab"], bw - 8)
        ly = sy + 26
        for line in lines[:2]:
            d.text((bx + bw / 2, ly), line, font=F["stat_lab"], fill=MUTED, anchor="ma")
            ly += 9

    # 4. region bar ------------------------------------------------
    ry = 150
    rh = 20
    counts = [("EUROPE", 7), ("MIDDLE EAST", 5), ("EAST ASIA", 2),
              ("S. ASIA", 1), ("SE ASIA", 2), ("N. AMERICA", 2),
              ("OCEANIA", 1), ("S. AMERICA", 1), ("AFRICA", 1)]
    seg = CW / 9
    for i, (name, n) in enumerate(counts):
        sx = M + i * seg
        d.rectangle([sx, ry, sx + seg, ry + rh], fill=REGIONS[name])
        d.line([(sx, ry), (sx, ry + rh)], fill="#FFFFFF", width=1)
        d.text((sx + seg / 2, ry + rh / 2), f"{name} {n}",
               font=F["region"], fill="#FFFFFF", anchor="mm")

    # 5. featured grid ---------------------------------------------
    gy = 174
    gutter = 8
    for i, card in enumerate(CARDS):
        col = i % 2
        row = i // 2
        cx = M + col * (CARD_W + gutter)
        cy = gy + row * (CARD_H + 5)
        draw_card(d, cx, cy, card)
    grid_bottom = gy + 5 * CARD_H + 4 * 5

    # 6. also-on list ---------------------------------------------
    ay = grid_bottom + 6
    d.text((M, ay), "ALSO ON SUNDAY 29 NOVEMBER \u2014 12 MORE DATED STORIES",
           font=F["section"], fill=INK)
    ay += 18
    col_w = (CW - 12) / 2
    for i, (n, region, text) in enumerate(ALSO):
        col = i // 6
        row = i % 6
        lx = M + col * (col_w + 12)
        ly = ay + row * 14
        num = f"{n}"
        d.text((lx, ly), num, font=F["also_num"], fill=REGIONS[region])
        d.text((lx + 17, ly), text, font=F["also"], fill=BODY)
        check_width(d, text, F["also"], col_w - 17, f"also {n}")
    also_bottom = ay + 6 * 14

    # 7. dates to watch -------------------------------------------
    ny = also_bottom + 6
    nh = 62
    d.rounded_rectangle([M, ny, W - M, ny + nh], radius=3,
                        fill=WASH, outline=LINE, width=1)
    d.text((M + 6, ny + 3), "WHAT HAPPENS NEXT \u2014 DATES TO WATCH",
           font=F["next_head"], fill=INK)
    ncol_w = (CW - 20) / 2
    for i, (place, text) in enumerate(NEXT):
        col = i // 3
        row = i % 3
        nx = M + 6 + col * (ncol_w + 8)
        nly = ny + 15 + row * 12
        d.text((nx, nly), place + " \u2014", font=F["next_b"], fill=INK)
        pw = tw(d, place + " \u2014 ", F["next_b"])
        d.text((nx + pw, nly), text, font=F["next"], fill=BODY)
        check_width(d, place + " \u2014 " + text, F["next"], ncol_w, f"next {place}")
    d.text((M + 6, ny + nh - 11),
           "Scheduled events only. No predictions presented as fact.",
           font=F["footer"], fill=GREY)

    # 8. DATE CHECK footer ---------------------------------------
    fy = ny + nh + 4
    d.line([(M, fy), (W - M, fy)], fill=LINE, width=1)
    d.text((M, fy + 2), "DATE CHECK", font=F["footer_b"], fill=INK)
    f1 = ("CONFIRMED = official count or several outlets.  CLAIM = one side's word only.  "
          "REPORTED = reported by named outlets.  TODAY = happening today, result not yet known.")
    f2 = ("Every story happened on, or was first reported on, Sunday 29 November 2026.  "
          "Drawings are not photographs.")
    d.text((M, fy + 14), f1, font=F["footer"], fill=MUTED)
    d.text((M, fy + 25), f2, font=F["footer"], fill=MUTED)
    check_width(d, f1, F["footer"], CW, "footer 1")
    check_width(d, f2, F["footer"], CW, "footer 2")

    # save + report
    out = "entry.png"
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(f"saved {out}: {len(data)} bytes, {img.width}x{img.height}")
    print("sha256", hashlib.sha256(data).hexdigest())
    print(f"grid bottom {grid_bottom}, also bottom {also_bottom}, "
          f"next {ny}..{ny + nh}, footer {fy}..{H}")
    if warnings:
        print(f"\n{len(warnings)} LAYOUT WARNINGS")
        for w_ in warnings:
            print("  " + w_)
    else:
        print("no layout warnings")


if __name__ == "__main__":
    main()

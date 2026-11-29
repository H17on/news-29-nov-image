#!/usr/bin/env python3
"""
draw_news.py - Generates entry.png: a 1024x1024 newspaper front page
summarizing world news for 29 November 2026.
Revised edition: enhanced typography, balanced grid geometry, DejaVuSansCondensed,
and refined visual hierarchy for high-legibility at 300px scale.
"""

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024

FONT_DIR = "/data/data/com.termux/files/usr/share/fonts/TTF"
FONT_SANS_COND = f"{FONT_DIR}/DejaVuSansCondensed.ttf"
FONT_BOLD_COND = f"{FONT_DIR}/DejaVuSansCondensed-Bold.ttf"
FONT_BOLD = f"{FONT_DIR}/DejaVuSans-Bold.ttf"

def wrap_text_to_lines(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        candidate = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), candidate, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), color="#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Typography hierarchy (all sizes >= 24px)
    font_masthead_title = ImageFont.truetype(FONT_BOLD, 68)
    font_masthead_sub = ImageFont.truetype(FONT_BOLD_COND, 26)
    font_badge = ImageFont.truetype(FONT_BOLD_COND, 24)
    font_headline = ImageFont.truetype(FONT_BOLD_COND, 40)
    font_body = ImageFont.truetype(FONT_SANS_COND, 28)
    font_footer = ImageFont.truetype(FONT_BOLD_COND, 25)

    # 1. Masthead
    date_text = "29 NOVEMBER 2026"
    sub_title = "WORLD NEWS IN ONE IMAGE — SUNDAY"

    date_bbox = draw.textbbox((0, 0), date_text, font=font_masthead_title)
    date_w = date_bbox[2] - date_bbox[0]
    draw.text(((WIDTH - date_w) // 2, 18), date_text, fill="#0F172A", font=font_masthead_title)

    sub_bbox = draw.textbbox((0, 0), sub_title, font=font_masthead_sub)
    sub_w = sub_bbox[2] - sub_bbox[0]
    draw.text(((WIDTH - sub_w) // 2, 90), sub_title, fill="#334155", font=font_masthead_sub)

    # Masthead borders
    draw.line([(20, 126), (WIDTH - 20, 126)], fill="#0F172A", width=3)
    draw.line([(20, 132), (WIDTH - 20, 132)], fill="#94A3B8", width=1)

    # 2. Six Story Panels (2 columns x 3 rows)
    stories = [
        {
            "tag": "SPAIN",
            "band_color": "#1E3A8A",
            "headline": "Spain votes in snap election",
            "sub": "Polls favour Feijoo's PP, likely needing Vox support"
        },
        {
            "tag": "AFGHANISTAN",
            "band_color": "#991B1B",
            "headline": "Blast beside a school kills 7 students",
            "sub": "Asadabad, Kunar — dozens wounded"
        },
        {
            "tag": "MYANMAR",
            "band_color": "#C2410C",
            "headline": "Airstrike hits a wedding",
            "sub": "Moe Bye — at least 21 killed, including 5 children"
        },
        {
            "tag": "RIYADH",
            "band_color": "#065F46",
            "headline": "Houthi missile at Riyadh intercepted",
            "sub": "Saudi-led coalition strikes back in Yemen"
        },
        {
            "tag": "ISRAEL",
            "band_color": "#312E81",
            "headline": "Netanyahu offers unity deal",
            "sub": "Eisenkot offered first term as PM in rotation"
        },
        {
            "tag": "ECONOMY",
            "band_color": "#1E293B",
            "headline": "France slips into recession",
            "sub": "GDP down 0.2% — as US Black Friday sales hit a record $13.1bn"
        }
    ]

    panel_w = 484
    panel_h = 264
    col_gap = 16
    row_gap = 19
    start_x = 20
    start_y = 146

    for idx, story in enumerate(stories):
        col = idx % 2
        row = idx // 2
        px = start_x + col * (panel_w + col_gap)
        py = start_y + row * (panel_h + row_gap)

        # Panel card background & crisp border
        draw.rectangle([px, py, px + panel_w, py + panel_h], fill="#F8FAFC", outline="#CBD5E1", width=2)

        # Solid coloured header band
        band_h = 44
        draw.rectangle([px, py, px + panel_w, py + band_h], fill=story["band_color"])

        # Tag label in header band
        tag_text = f"[{story['tag']}]"
        draw.text((px + 16, py + 10), tag_text, fill="#FFFFFF", font=font_badge)

        # Usable text area
        text_max_w = panel_w - 32
        text_x = px + 16

        # Headline (max 2 lines, bold, >= 40px)
        h_lines = wrap_text_to_lines(draw, story["headline"], font_headline, text_max_w)
        h_y = py + band_h + 14
        for line in h_lines[:2]:
            draw.text((text_x, h_y), line, fill="#0F172A", font=font_headline)
            h_y += 44

        # Sub line divider
        sep_y = py + band_h + 108
        draw.line([(text_x, sep_y), (px + panel_w - 16, sep_y)], fill="#CBD5E1", width=1)

        # Sub line (body text, >= 28px)
        s_lines = wrap_text_to_lines(draw, story["sub"], font_body, text_max_w)
        s_y = sep_y + 12
        for line in s_lines:
            draw.text((text_x, s_y), line, fill="#334155", font=font_body)
            s_y += 34

    # 3. Footer
    draw.line([(20, 976), (WIDTH - 20, 976)], fill="#94A3B8", width=1)
    draw.line([(20, 981), (WIDTH - 20, 981)], fill="#0F172A", width=2)

    footer_text = "29 NOVEMBER 2026 • WORLD NEWS IN ONE IMAGE"
    footer_bbox = draw.textbbox((0, 0), footer_text, font=font_footer)
    footer_w = footer_bbox[2] - footer_bbox[0]
    draw.text(((WIDTH - footer_w) // 2, 993), footer_text, fill="#334155", font=font_footer)

    # Save PNG
    img.save("entry.png", "PNG", optimize=True)
    print("Successfully generated revised entry.png")

if __name__ == "__main__":
    main()


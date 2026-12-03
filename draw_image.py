#!/usr/bin/env python3
"""Draw the news-image entry v2: a one-page front page summing up
Thursday 3 December 2026, rendered with PIL (DejaVu fonts).

Written from scratch in this session (2026-12-03). Layout/content inspired
by a reference front page Tien shared; every pixel here is drawn by this
script -- no image bytes were copied in. Icons are simple vector shapes
drawn with PIL primitives, one per headline, so each story reads from its
picture as well as its words.

Facts verified against 3 Dec 2026 reporting (earlier session's verified
list + spot-checks): Bitcoin ~$56,100, gold ~$3,663, Dow +0.6% (7-day
streak, longest since May 2025), Nasdaq -0.5%, ADP +76,000 jobs in
November (forecast 80,000), US jobs report Fri Dec 4 (forecast ~90,000),
Fed meeting Dec 9, Kyiv strikes 21-25 killed, Epstein bill Senate
unanimous voice vote Dec 2 / House 419-4, Kim-Xi first state visit in
44 years. Deliberately NOT claimed: "11 hours" of Nvidia grilling and a
gold 52-week high of $5,518 (both unverified).

Output: entry.png, 800x1024, well under the 1 MiB / 1024x1024 gate.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 800, 1024
M = 16                      # outer margin
CW = W - 2 * M              # content width = 768
PAPER = (246, 241, 231)
INK = (22, 22, 22)
BODY = (43, 43, 43)
GREY = (96, 94, 88)
CARD = (255, 255, 255)
LINEC = (212, 204, 190)
RED = (193, 39, 45)
DARKRED = (127, 29, 46)
NAVY = (22, 36, 77)
BLUE = (31, 78, 121)
PURPLE = (106, 63, 181)
ORANGE = (217, 122, 6)
GREEN = (30, 125, 50)
GOLD = (240, 180, 41)
GOLD_D = (154, 123, 10)
GOLD_L = (255, 217, 138)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, path, size, max_w, max_lines):
    """Shrink font until the wrapped text fits in max_lines; return (font, lines)."""
    while size > 10:
        f = font(path, size)
        lines = wrap(d, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 1
    return font(path, size), wrap(d, text, font(path, size), max_w)


def hgrad(w, h, c1, c2):
    """Horizontal linear gradient as an image."""
    g = Image.new("RGB", (256, 1))
    px = g.load()
    for i in range(256):
        t = i / 255.0
        px[i, 0] = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
    return g.resize((w, h))


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ================= header banner =================
BH = 100
img.paste(hgrad(W, BH, NAVY, DARKRED), (0, 0))
d.rectangle([0, BH - 4, W, BH], fill=GOLD)
f_title = font(SERIF_B, 44)
title_a, title_b = "THE WORLD ", "IN ONE DAY"
wa = d.textlength(title_a, font=f_title)
wb = d.textlength(title_b, font=f_title)
tx = (W - wa - wb) / 2
d.text((tx, 12), title_a, font=f_title, fill=(255, 255, 255))
d.text((tx + wa, 12), title_b, font=f_title, fill=GOLD)
f_date = font(SANS_B, 19)
dt = "THURSDAY, 3 DECEMBER 2026"
d.text(((W - d.textlength(dt, font=f_date)) / 2, 62), dt, font=f_date, fill=GOLD_L)
f_sub = font(SANS, 13)
sb = "Politics · War · Finance & Crypto · Stocks · Gold — at a glance"
d.text(((W - d.textlength(sb, font=f_sub)) / 2, 79), sb, font=f_sub, fill=(235, 235, 235))

y = BH + 10

# ================= market strip: 5 cards =================
STRIP_H = 54
gap = 8
cw = (CW - 4 * gap) // 5
markets = [
    ("BITCOIN", "≈ $56,100", RED, "▼"),
    ("GOLD /OZ", "≈ $3,663", GOLD_D, ""),
    ("DOW (DEC 2)", "+0.6%", GREEN, "▲"),
    ("NASDAQ (DEC 2)", "-0.5%", RED, "▼"),
    ("US 10-YR YIELD", "> 5%", RED, "▲"),
]
for i, (label, val, col, tri) in enumerate(markets):
    x = M + i * (cw + gap)
    d.rounded_rectangle([x, y, x + cw, y + STRIP_H], radius=8,
                        fill=CARD, outline=LINEC, width=1)
    f_l = font(SANS_B, 11)
    d.text((x + cw / 2 - d.textlength(label, font=f_l) / 2, y + 6),
           label, font=f_l, fill=GREY)
    f_v = font(SANS_B, 19)
    vt = (tri + " " if tri else "") + val
    d.text((x + cw / 2 - d.textlength(vt, font=f_v) / 2, y + 26),
           vt, font=f_v, fill=col)
    d.rectangle([x + 8, y + STRIP_H - 3, x + cw - 8, y + STRIP_H],
                fill=col)
y += STRIP_H + 10

# ================= icons =================
def badge(cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg, outline=(255, 255, 255), width=2)


def icon_explosion(cx, cy, r):
    badge(cx, cy, r, (253, 232, 232))
    pts = []
    for i in range(24):
        ang = math.pi * i / 12 - math.pi / 2
        rr = r * 0.82 if i % 2 == 0 else r * 0.38
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(245, 158, 11), outline=(217, 119, 6))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(239, 68, 68))


def icon_scroll(cx, cy, r):
    badge(cx, cy, r, (227, 237, 247))
    d.rectangle([cx - 14, cy - 13, cx + 14, cy + 15], fill=(255, 248, 225),
                outline=(201, 162, 39), width=1)
    d.ellipse([cx - 16, cy - 18, cx + 16, cy - 8], fill=(232, 217, 168),
              outline=(201, 162, 39), width=1)
    d.ellipse([cx - 16, cy + 10, cx + 16, cy + 20], fill=(232, 217, 168),
              outline=(201, 162, 39), width=1)
    for j, yy in enumerate((cy - 4, cy + 2, cy + 8)):
        d.line([(cx - 10, yy), (cx + 10 - j * 3, yy)], fill=(120, 110, 80), width=2)


def icon_handshake(cx, cy, r):
    badge(cx, cy, r, (253, 232, 232))
    # sleeves
    d.polygon([(cx - r + 4, cy + 6), (cx - 6, cy - 8), (cx - 2, cy + 2),
               (cx - r + 6, cy + 14)], fill=NAVY)
    d.polygon([(cx + r - 4, cy + 6), (cx + 6, cy - 8), (cx + 2, cy + 2),
               (cx + r - 6, cy + 14)], fill=DARKRED)
    # clasped hands: two overlapping ellipses, fingers as short lines
    d.ellipse([cx - 13, cy - 9, cx + 1, cy + 9], fill=(242, 200, 155))
    d.ellipse([cx - 1, cy - 9, cx + 13, cy + 9], fill=(232, 176, 106))
    for j in range(3):
        yy = cy - 4 + j * 5
        d.line([(cx - 7, yy), (cx + 7, yy - 2)], fill=(150, 100, 60), width=2)


def icon_microphone(cx, cy, r):
    badge(cx, cy, r, (236, 228, 247))
    d.rounded_rectangle([cx - 8, cy - 16, cx + 8, cy + 4], radius=7,
                        fill=(74, 74, 106))
    for yy in (cy - 10, cy - 4, cy + 2):
        d.line([(cx - 7, yy), (cx + 7, yy)], fill=(180, 180, 205), width=2)
    d.arc([cx - 12, cy - 2, cx + 12, cy + 18], start=0, end=180,
          fill=(74, 74, 106), width=3)
    d.line([(cx, cy + 8), (cx, cy + 16)], fill=(74, 74, 106), width=3)
    d.line([(cx - 8, cy + 16), (cx + 8, cy + 16)], fill=(74, 74, 106), width=3)


def icon_chart_down(cx, cy, r):
    badge(cx, cy, r, (253, 238, 218))
    for gx in (cx - 12, cx, cx + 12):
        d.line([(gx, cy - 14), (gx, cy + 14)], fill=(220, 220, 220), width=1)
    for gy in (cy - 7, cy + 7):
        d.line([(cx - 14, gy), (cx + 14, gy)], fill=(220, 220, 220), width=1)
    pts = [(cx - 13, cy - 8), (cx - 4, cy - 2), (cx + 2, cy - 5),
           (cx + 13, cy + 10)]
    d.line(pts, fill=RED, width=3, joint="curve")
    d.polygon([(cx + 13, cy + 10), (cx + 4, cy + 8), (cx + 11, cy + 1)],
              fill=RED)


def icon_bars_up(cx, cy, r):
    badge(cx, cy, r, (226, 242, 228))
    base = cy + 14
    for j, hh in enumerate((10, 17, 24, 31)):
        x0 = cx - 14 + j * 8
        d.rectangle([x0, base - hh, x0 + 6, base], fill=(46, 160, 67))
    pts = [(cx - 13, cy + 6), (cx - 3, cy - 4), (cx + 5, cy - 8),
           (cx + 14, cy - 14)]
    d.line(pts, fill=GREEN, width=3, joint="curve")
    d.polygon([(cx + 14, cy - 14), (cx + 5, cy - 14), (cx + 12, cy - 5)],
              fill=GREEN)


def icon_coin(cx, cy, r):
    badge(cx, cy, r, (253, 243, 208))
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=GOLD,
              outline=(184, 134, 11), width=2)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=(184, 134, 11),
              width=1)
    f_d = font(SERIF_B, 20)
    s = "$"
    d.text((cx - d.textlength(s, font=f_d) / 2, cy - 11), s, font=f_d,
           fill=(138, 101, 8))


def icon_calendar(cx, cy, s=20):
    d.rounded_rectangle([cx - s, cy - s + 4, cx + s, cy + s], radius=4,
                        fill=(255, 255, 255), outline=GOLD_D, width=2)
    d.rectangle([cx - s, cy - s + 4, cx + s, cy - s + 12], fill=RED)
    d.line([(cx - 10, cy - s + 1), (cx - 10, cy - s + 7)], fill=(90, 90, 90), width=3)
    d.line([(cx + 10, cy - s + 1), (cx + 10, cy - s + 7)], fill=(90, 90, 90), width=3)
    f_c = font(SANS_B, 15)
    t = "4"
    d.text((cx - d.textlength(t, font=f_c) / 2, cy - 6), t, font=f_c, fill=INK)


# ================= lead story =================
LEAD_H = 182
d.rounded_rectangle([M, y, M + CW, y + LEAD_H], radius=10, fill=CARD,
                    outline=(193, 39, 45), width=2)
d.rounded_rectangle([M, y, M + CW, y + 26], radius=10, fill=RED)
d.rectangle([M, y + 16, M + CW, y + 26], fill=RED)
f_k = font(SANS_B, 13)
d.text((M + 12, y + 5), "UKRAINE  ·  LEAD STORY", font=f_k, fill=(255, 255, 255))
icon_explosion(M + 48, y + 82, 30)
f_h = font(SERIF_B, 33)
d.text((M + 92, y + 40), "KYIV UNDER FIRE", font=f_h, fill=INK)
lead_body = ("Russian drone and missile strikes killed 21–25 people across "
             "Ukraine; the German embassy and National Opera in central Kyiv "
             "were damaged. At NATO talks in Brussels, US Secretary of State "
             "Marco Rubio warned the war could spread beyond Ukraine.")
f_b, lead_lines = fit_lines(d, lead_body, SANS, 14, CW - 92 - 12, 3)
ly = y + 84
for ln in lead_lines:
    d.text((M + 92, ly), ln, font=f_b, fill=BODY)
    ly += f_b.size + 4
chips = [("21–25 killed", RED), ("German embassy hit", PURPLE),
         ("Kharkiv strike: 6 killed", DARKRED),
         ("NATO meets in Brussels", BLUE)]
cx = M + 92
f_c = font(SANS_B, 12)
for txt, col in chips:
    tw = d.textlength(txt, font=f_c) + 18
    d.rounded_rectangle([cx, y + LEAD_H - 30, cx + tw, y + LEAD_H - 8],
                        radius=11, fill=col)
    d.text((cx + 9, y + LEAD_H - 27), txt, font=f_c, fill=(255, 255, 255))
    cx += tw + 8
y += LEAD_H + 10

# ================= story grid: 2 cols x 3 rows =================
GAP = 10
HALF = (CW - GAP) // 2


def story_card(x, y, w, h, kicker, accent, icon_fn, headline, body,
               head_size=20, body_max_lines=4):
    d.rounded_rectangle([x, y, x + w, y + h], radius=9, fill=CARD,
                        outline=LINEC, width=1)
    d.rounded_rectangle([x, y, x + w, y + 24], radius=9, fill=accent)
    d.rectangle([x, y + 14, x + w, y + 24], fill=accent)
    f_k2 = font(SANS_B, 12)
    d.text((x + 10, y + 5), kicker, font=f_k2, fill=(255, 255, 255))
    icon_fn(x + 34, y + 54, 26)
    f_h2 = font(SERIF_B, head_size)
    hw = w - 68 - 12
    # wrap headline to at most 2 lines
    hl = wrap(d, headline, f_h2, hw)
    while len(hl) > 2 and head_size > 15:
        head_size -= 1
        f_h2 = font(SERIF_B, head_size)
        hl = wrap(d, headline, f_h2, hw)
    hy = y + 34
    for ln in hl:
        d.text((x + 68, hy), ln, font=f_h2, fill=INK)
        hy += f_h2.size + 2
    f_b2, bl = fit_lines(d, body, SANS, 13, w - 24, body_max_lines)
    # body starts below the headline, bottom-anchored if there is room
    bottom_top = y + h - 10 - len(bl) * (f_b2.size + 4)
    by = max(hy + 6, bottom_top)
    for ln in bl:
        d.text((x + 12, by), ln, font=f_b2, fill=BODY)
        by += f_b2.size + 4


ROW_H = [152, 138, 138]
stories = [
    # row 1
    (dict(kicker="WASHINGTON · POLITICS", accent=BLUE, icon_fn=icon_scroll,
          headline="EPSTEIN FILES BILL HEADS TO TRUMP",
          body="The Senate passed the Epstein Files Transparency Act II "
               "unanimously by voice vote on Dec 2, a day after the House "
               "approved it 419–4."),
     dict(kicker="BEIJING · DIPLOMACY", accent=DARKRED, icon_fn=icon_handshake,
          headline="KIM MEETS XI IN BEIJING",
          body="Kim Jong Un held talks with Xi Jinping on his first state "
               "visit to China by a North Korean leader in 44 years.")),
    # row 2
    (dict(kicker="TECH · WASHINGTON", accent=PURPLE, icon_fn=icon_microphone,
          headline="NVIDIA CHIEF GRILLED",
          body="Jensen Huang faces a Senate hearing over AI chips reaching "
               "China, denying knowledge of espionage."),
     dict(kicker="CRYPTO", accent=ORANGE, icon_fn=icon_chart_down,
          headline="BITCOIN SLIDES",
          body="Down as much as 5% to about $56,100 this morning, roughly "
               "36% lower year to date, as Treasury yields top 5% and the "
               "dollar sits near a 21-month high.")),
    # row 3
    (dict(kicker="WALL STREET · STOCKS", accent=GREEN, icon_fn=icon_bars_up,
          headline="DOW EXTENDS WIN STREAK TO 7 DAYS",
          body="Dow +0.6%, its longest run since May 2025. The S&P 500 ended "
               "slightly lower and the Nasdaq fell 0.5% amid questions over "
               "AI spending."),
     dict(kicker="GOLD", accent=GOLD_D, icon_fn=icon_coin,
          headline="GOLD STALLS NEAR $3,660",
          body="Held down by a strong dollar and bets on a Fed hike. "
               "Analysts flag support near $3,600.")),
]
for r in range(3):
    for c in range(2):
        story_card(M + c * (HALF + GAP), y, HALF, ROW_H[r], **stories[r][c])
    y += ROW_H[r] + GAP

# ================= watch next =================
WN_H = 56
x0, y0 = M, y
# dashed gold border
for xx in range(x0, x0 + CW, 14):
    d.line([(xx, y0), (min(xx + 9, x0 + CW), y0)], fill=GOLD, width=2)
    d.line([(xx, y0 + WN_H), (min(xx + 9, x0 + CW), y0 + WN_H)], fill=GOLD, width=2)
for yy in range(y0, y0 + WN_H, 14):
    d.line([(x0, yy), (x0, min(yy + 9, y0 + WN_H))], fill=GOLD, width=2)
    d.line([(x0 + CW, yy), (x0 + CW, min(yy + 9, y0 + WN_H))], fill=GOLD, width=2)
d.rounded_rectangle([x0 + 2, y0 + 2, x0 + CW - 2, y0 + WN_H - 2], radius=8,
                    fill=(255, 250, 225))
icon_calendar(x0 + 34, y0 + WN_H // 2, 19)
wn = ("WATCH NEXT:  Fri, Dec 4 — US jobs report (forecast ~90,000).   "
      "Dec 9 — Fed meeting; a 25-basis-point hike is nearly fully priced "
      "in (rates now 3.75%–4.00%).")
f_wn, wn_lines = fit_lines(d, wn, SANS, 14, CW - 68 - 12, 2)
# bold the "WATCH NEXT:" lead-in by drawing first line's prefix in bold
wy = y0 + (WN_H - len(wn_lines) * (f_wn.size + 3)) // 2
for ln in wn_lines:
    d.text((x0 + 62, wy), ln, font=f_wn, fill=BODY)
    wy += f_wn.size + 3
y += WN_H + 6

# ================= also today =================
AT_H = 92
d.rounded_rectangle([M, y, M + CW, y + AT_H], radius=9,
                    fill=(235, 229, 216), outline=LINEC, width=1)
f_a = font(SANS_B, 14)
d.text((M + 12, y + 8), "ALSO TODAY", font=f_a, fill=INK)
items = [
    "UK ambassador's residence in Kyiv hit by shrapnel a day earlier.",
    "Most NATO ministers cool on shooting down Russian missiles over Ukraine.",
    "Bitcoin's 50-day average is nearing a drop below its 200-day (CoinDesk).",
    "ADP: US private employers added 76,000 jobs in November (forecast 80,000).",
]
f_i = font(SANS, 12)
col_w = (CW - 24 - 16) // 2
for i, it in enumerate(items):
    ix = M + 12 + (i % 2) * (col_w + 16)
    iy = y + 30 + (i // 2) * 34
    lines = wrap(d, it, f_i, col_w - 14)
    d.text((ix, iy), "•", font=f_i, fill=RED)
    ly2 = iy
    for ln in lines[:2]:
        d.text((ix + 12, ly2), ln, font=f_i, fill=BODY)
        ly2 += f_i.size + 3
y += AT_H + 4

# ================= footer =================
f_f = font(SANS, 12)
foot1 = "Compiled from Reuters, AP, AFP, CNBC, CoinDesk, NPR, ABC News · Thursday 3 December 2026"
foot2 = "Market figures are as reported at the time of writing and may change. Not investment advice."
for fl in (foot1, foot2):
    d.text(((W - d.textlength(fl, font=f_f)) / 2, y), fl, font=f_f, fill=GREY)
    y += 16

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, "PNG", optimize=True)
print("wrote", out, os.path.getsize(out), "bytes, size", img.size)
print("final y (after footer):", y, "canvas H:", H)

#!/usr/bin/env python3
"""Build entry.png for make.fun bounty news-image-20261205.

Draws a one-page newspaper front page for Saturday 5 December 2026 with
Pillow (development tool only; the entry program main.ts just copies the
finished entry.png, stdlib only, no network, deterministic).

Stories were checked against AP / Reuters / CNN / USA Today / WSJ /
CCTV-Xinhua / Investopedia reporting of 5 Dec 2026. See SOURCES.md.
No photos are used: every picture element is a flat vector-style drawing.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 24, 39)
NAVY = (23, 37, 84)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
TEAL = (13, 116, 128)
ORANGE = (234, 88, 12)
GREY = (100, 116, 139)
LIGHT = (255, 255, 255)
CARD = (255, 255, 255)
LINE = (17, 24, 39)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, fill=INK, spacing=4):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def kicker(draw, x, y, label, color):
    f = font(SANS_B, 22)
    draw.text((x, y), label, font=f, fill=color)
    return y + 30


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- top strip ----
d.rectangle([0, 0, W, 34], fill=NAVY)
d.text((24, 6), "WORLD NEWS  •  ONE DAY, IN ONE IMAGE", font=font(SANS_B, 20), fill=LIGHT)
d.text((W - 24, 6), "5 DEC 2026", font=font(SANS_B, 20), fill=LIGHT, anchor="ra")

# ---- masthead ----
d.text((W // 2, 52), "THE WORLD", font=font(SERIF_B, 88), fill=INK, anchor="ma")
d.text((W // 2, 148), "SATURDAY, 5 DECEMBER 2026", font=font(SANS_B, 30), fill=RED, anchor="ma")
d.line([24, 192, W - 24, 192], fill=INK, width=4)
d.line([24, 200, W - 24, 200], fill=INK, width=1)

# ---- LEAD: Fort Hood ----
ly = 214
d.rectangle([24, ly, W - 24, ly + 190], fill=CARD, outline=INK, width=2)
# star panel on the right
d.rectangle([W - 300, ly, W - 24, ly + 190], fill=NAVY)
# white star (5-point, computed)
import math
cx, cy, r1, r2 = W - 162, ly + 82, 58, 23
pts = []
for i in range(10):
    r = r1 if i % 2 == 0 else r2
    a = -math.pi / 2 + i * math.pi / 5
    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
d.polygon(pts, fill=LIGHT)
d.text((W - 162, ly + 148), "SINCE 1961", font=font(SANS_B, 22), fill=LIGHT, anchor="ma")
kicker(d, 44, ly + 14, "LEAD  •  UNITED STATES", RED)
d.text((44, ly + 42), "Fort Hood shooter", font=font(SERIF_B, 40), fill=INK)
d.text((44, ly + 84), "executed by firing squad", font=font(SERIF_B, 40), fill=INK)
text_block(d, 44, ly + 132, "Nidal Hasan, 56, pronounced dead at 1:17 p.m. — the first U.S. military execution since 1961.",
           font(SANS, 22), 640, spacing=2)

# ---- Row 2: two cards ----
ry = 416
cw = (W - 48 - 16) // 2
for i, (label, color, head, body) in enumerate([
    ("PAKISTAN", TEAL, "Mine siege ends:\n8 hostages killed",
     "Militants seized the Reko Diq mine. Seven gunmen and one soldier were killed."),
    ("UKRAINE", BLUE, "Russian strikes kill\nat least 12",
     "Missiles and drones hit Kyiv and the Kaniv dam on the Dnipro."),
]):
    x = 24 + i * (cw + 16)
    d.rectangle([x, ry, x + cw, ry + 188], fill=CARD, outline=INK, width=2)
    d.rectangle([x, ry, x + cw, ry + 8], fill=color)
    kicker(d, x + 18, ry + 18, label, color)
    y = ry + 48
    for line in head.split("\n"):
        d.text((x + 18, y), line, font=font(SERIF_B, 32), fill=INK)
        y += 40
    text_block(d, x + 18, y + 6, body, font(SANS, 21), cw - 36, spacing=2)

# ---- Row 3: three cards ----
ry2 = 620
cw3 = (W - 48 - 32) // 3
cards3 = [
    ("STRAIT OF HORMUZ", NAVY, "U.S. F-16 down;\npilot rescued",
     "Jet down; drone boat rescued the pilot.", ORANGE),
    ("CHINA", RED, "Tunnel fire\nkills 26",
     "Truck fire in the Jikeng tunnel trapped a bus.", TEAL),
    ("MARKETS", ORANGE, "Bitcoin below\n$50,000",
     "First time since Aug 2024, as quantum fears grow.", BLUE),
]
for i, (label, color, head, body, _accent) in enumerate(cards3):
    x = 24 + i * (cw3 + 16)
    d.rectangle([x, ry2, x + cw3, ry2 + 188], fill=CARD, outline=INK, width=2)
    d.rectangle([x, ry2, x + cw3, ry2 + 8], fill=color)
    # bitcoin coin icon on the markets card
    if i == 2:
        d.ellipse([x + cw3 - 52, ry2 + 16, x + cw3 - 16, ry2 + 52], fill=(247, 147, 26), outline=INK, width=2)
        d.text((x + cw3 - 34, ry2 + 19), "B", font=font(SANS_B, 26), fill=LIGHT, anchor="ma")
    kicker(d, x + 16, ry2 + 18, label, color)
    y = ry2 + 48
    for line in head.split("\n"):
        d.text((x + 16, y), line, font=font(SERIF_B, 30), fill=INK)
        y += 38
    text_block(d, x + 16, y + 6, body, font(SANS, 20), cw3 - 32, spacing=2)

# ---- Bottom strip: also today ----
by = 824
d.rectangle([24, by, W - 24, by + 118], fill=NAVY)
d.text((44, by + 12), "ALSO TODAY", font=font(SANS_B, 22), fill=(253, 224, 71))
items = [
    ("SAROV, RUSSIA", "Blast at a nuclear centre kills 5; no radiation release reported."),
    ("SEOUL", "Ex-president Yoon's sentence cut from 30 years to 23 years."),
    ("WASHINGTON", "Waltz named press secretary; Bolton gets 6 months."),
]
y = by + 42
for label, body in items:
    d.text((44, y), label + "  —  ", font=font(SANS_B, 21), fill=LIGHT)
    w = d.textlength(label + "  —  ", font=font(SANS_B, 21))
    d.text((44 + w, y), body, font=font(SANS, 21), fill=(226, 232, 240))
    y += 26

# ---- footer ----
d.text((24, 958), "Sources: AP, Reuters, CNN, USA Today, WSJ, CCTV / Xinhua, Investopedia.",
       font=font(SANS, 18), fill=GREY)

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)

#!/usr/bin/env python3
"""Render entry.png: a one-day world-news front page for 25 November 2026."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1024
PAPER = (245, 240, 230)
PAPER_DARK = (237, 230, 217)
CARD = (253, 250, 244)
INK = (20, 27, 40)
MUTED = (94, 99, 110)
RULE = (208, 199, 184)
RED = (191, 52, 42)
AMBER = (222, 148, 47)
TEAL = (30, 119, 116)
BLUE = (45, 84, 143)
INDIGO = (76, 67, 138)
OLIVE = (104, 122, 62)

FONT_DIR = "C:/Windows/Fonts/"


def font(name: str, size: int, variation: str | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(FONT_DIR + name, size)
    if variation:
        try:
            f.set_variation_by_name(variation)
        except Exception:
            pass
    return f


HEAD = lambda s: font("bahnschrift.ttf", s, "Bold Condensed")
HEAVY = lambda s: font("ariblk.ttf", s)
BODY = lambda s: font("segoeui.ttf", s)
BODY_B = lambda s: font("segoeuib.ttf", s)
BODY_SB = lambda s: font("bahnschrift.ttf", s, "SemiBold")


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vgrad(size, top, bottom):
    w, h = size
    im = Image.new("RGB", (1, h))
    px = im.load()
    for y in range(h):
        px[0, y] = lerp(top, bottom, y / max(1, h - 1))
    return im.resize((w, h), Image.BILINEAR)


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def paste_art(base, box, art, radius=7):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    art = art.resize((w, h), Image.LANCZOS)
    base.paste(art, (x0, y0), rounded_mask((w, h), radius))


def add_grain(im, amount=7, seed=7):
    rnd = random.Random(seed)
    noise = Image.new("L", (W, H))
    noise.putdata([128 + rnd.randint(-amount, amount) for _ in range(W * H)])
    grain = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(im, grain, 0.045)


def text_w(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def glow_circle(im, center, radius, color, strength=110):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 18
    for i in range(steps, 0, -1):
        r = int(radius * i / steps)
        a = int(strength * (1 - i / steps) ** 2)
        d.ellipse((center[0] - r, center[1] - r, center[0] + r, center[1] + r),
                  fill=color + (a,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.18))
    im.alpha_composite(layer)


def star(draw, cx, cy, r, color):
    points = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        points.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    draw.polygon(points, fill=color)


# ---------------------------------------------------------------------------
# Story art
# ---------------------------------------------------------------------------

def art_hormuz(w, h):
    im = vgrad((w, h), (36, 55, 70), (231, 137, 68)).convert("RGBA")
    d = ImageDraw.Draw(im)
    glow_circle(im, (int(w * 0.68), int(h * 0.48)), int(h * 0.46), (255, 190, 90), 150)
    # sea
    sea_top = int(h * 0.68)
    d.rectangle((0, sea_top, w, h), fill=(21, 45, 58))
    for i in range(7):
        y = sea_top + 6 + i * 9
        d.line((0, y, w, y), fill=(40 + i * 4, 82 + i * 3, 94), width=1)
    # distant refinery
    d.rectangle((w * 0.05, sea_top - 34, w * 0.30, sea_top), fill=(38, 44, 52))
    for x in (0.08, 0.13, 0.19, 0.25):
        d.rectangle((w * x, sea_top - 54, w * x + 5, sea_top - 34), fill=(45, 50, 58))
        d.ellipse((w * x - 4, sea_top - 61, w * x + 9, sea_top - 50), fill=(198, 120, 55))
    # tanker
    hull = [(w * 0.20, h * 0.81), (w * 0.80, h * 0.81), (w * 0.74, h * 0.92), (w * 0.27, h * 0.92)]
    d.polygon([(x, y) for x, y in hull], fill=(24, 30, 40))
    d.rectangle((w * 0.62, h * 0.70, w * 0.73, h * 0.82), fill=(238, 234, 222))
    d.rectangle((w * 0.64, h * 0.72, w * 0.71, h * 0.75), fill=(35, 52, 66))
    d.rectangle((w * 0.665, h * 0.64, w * 0.695, h * 0.72), fill=(198, 74, 52))
    d.rectangle((w * 0.69, h * 0.66, w * 0.70, h * 0.72), fill=(30, 30, 34))
    # flames
    flames = [
        (0.34, 0.80, 0.44, 0.52, (249, 199, 74)),
        (0.44, 0.81, 0.51, 0.42, (242, 143, 47)),
        (0.50, 0.81, 0.60, 0.50, (249, 199, 74)),
        (0.57, 0.80, 0.64, 0.58, (226, 92, 42)),
    ]
    for fx0, fy0, fx1, fy1, col in flames:
        d.polygon([(w * fx0, h * fy0), (w * ((fx0 + fx1) / 2), h * fy1),
                   (w * fx1, h * fy0)], fill=col)
        d.polygon([(w * (fx0 + 0.015), h * fy0), (w * ((fx0 + fx1) / 2), h * (fy1 + 0.07)),
                   (w * (fx1 - 0.015), h * fy0)], fill=(255, 230, 150))
    # smoke
    smoke = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smoke)
    for i, (cx, cy, r) in enumerate([(0.46, 0.42, 0.10), (0.50, 0.30, 0.12), (0.44, 0.18, 0.13), (0.53, 0.10, 0.14)]):
        sd.ellipse((w * (cx - r), h * (cy - r * 0.7), w * (cx + r), h * (cy + r * 0.7)),
                   fill=(38, 38, 42, 150 - i * 25))
    smoke = smoke.filter(ImageFilter.GaussianBlur(4))
    im.alpha_composite(smoke)
    # drone
    dx, dy = w * 0.80, h * 0.16
    d.line((dx - 18, dy, dx + 18, dy), fill=(22, 26, 32), width=3)
    d.line((dx, dy - 4, dx, dy + 9), fill=(22, 26, 32), width=3)
    for sx in (-22, 22):
        d.line((dx + sx, dy - 7, dx + sx, dy + 3), fill=(22, 26, 32), width=2)
    d.line((dx, dy + 10, w * 0.60, h * 0.60), fill=(255, 220, 140), width=1)
    return im.convert("RGB")


def art_ukraine(w, h):
    im = vgrad((w, h), (12, 20, 44), (39, 66, 104)).convert("RGBA")
    d = ImageDraw.Draw(im)
    rnd = random.Random(11)
    for _ in range(55):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.55))
        d.ellipse((x, y, x + 1, y + 1), fill=(190, 205, 230))
    # ground
    d.rectangle((0, int(h * 0.80), w, h), fill=(16, 26, 34))
    d.line((0, int(h * 0.80), w, int(h * 0.80)), fill=(96, 120, 140), width=1)
    # pylon
    px = int(w * 0.72)
    top, base = int(h * 0.20), int(h * 0.80)
    d.line((px - 22, base, px, top), fill=(120, 138, 154), width=3)
    d.line((px + 22, base, px, top), fill=(120, 138, 154), width=3)
    for i in range(1, 5):
        y = top + (base - top) * i / 5
        half = 4 + 18 * i / 5
        d.line((px - half, y, px + half, y), fill=(120, 138, 154), width=2)
        d.line((px - half, y, px + half, y + (base - top) / 5), fill=(90, 106, 120), width=1)
        d.line((px + half, y, px - half, y + (base - top) / 5), fill=(90, 106, 120), width=1)
    d.line((px - 34, top + 12, px + 34, top + 12), fill=(150, 168, 184), width=3)
    d.line((px - 30, top + 22, px + 30, top + 22), fill=(150, 168, 184), width=3)
    # wires
    d.line((0, top + 12, px - 34, top + 12), fill=(90, 106, 120), width=1)
    d.line((px + 34, top + 12, w, top + 22), fill=(90, 106, 120), width=1)
    # explosion
    ex, ey = px + 4, int(h * 0.66)
    glow_circle(im, (ex, ey), int(h * 0.30), (255, 130, 50), 160)
    star(d, ex, ey, 30, (255, 196, 80))
    d.ellipse((ex - 12, ey - 12, ex + 12, ey + 12), fill=(255, 240, 190))
    # drones
    for cx, cy, s in [(0.24, 0.20, 1.0), (0.40, 0.31, 0.72), (0.58, 0.15, 0.55)]:
        x, y = w * cx, h * cy
        d.polygon([(x - 20 * s, y), (x, y - 7 * s), (x + 20 * s, y), (x, y + 4 * s)], fill=(20, 24, 30))
        d.line((x - 14 * s, y + 4 * s, x + 14 * s, y + 4 * s), fill=(20, 24, 30), width=2)
    # tracer
    d.line((w * 0.28, h * 0.22, w * 0.55, h * 0.52), fill=(255, 170, 90), width=2)
    return im.convert("RGB")


def art_sudan(w, h):
    im = vgrad((w, h), (232, 193, 134), (178, 105, 60)).convert("RGBA")
    d = ImageDraw.Draw(im)
    glow_circle(im, (int(w * 0.22), int(h * 0.30)), int(h * 0.34), (255, 225, 160), 140)
    # ground
    d.rectangle((0, int(h * 0.76), w, h), fill=(120, 76, 49))
    # buildings
    d.polygon([(0, h * 0.76), (0, h * 0.48), (w * 0.18, h * 0.52), (w * 0.18, h * 0.76)], fill=(112, 84, 66))
    d.polygon([(w * 0.16, h * 0.76), (w * 0.16, h * 0.52), (w * 0.37, h * 0.56),
               (w * 0.44, h * 0.48), (w * 0.44, h * 0.76)], fill=(126, 92, 70))
    d.polygon([(w * 0.56, h * 0.76), (w * 0.56, h * 0.55), (w * 0.72, h * 0.58),
               (w * 0.80, h * 0.50), (w * 0.80, h * 0.76)], fill=(110, 80, 62))
    d.polygon([(w * 0.80, h * 0.76), (w * 0.80, h * 0.60), (w, h * 0.64), (w, h * 0.76)], fill=(125, 92, 70))
    # windows
    for bx, by, bw in [(0.04, 0.56, 0.11), (0.20, 0.60, 0.13), (0.60, 0.62, 0.15)]:
        for i in range(3):
            for j in range(2):
                x = w * (bx + i * 0.032)
                y = h * (by + j * 0.06)
                d.rectangle((x, y, x + 5, y + 7), fill=(58, 46, 40))
    # broken roof notch
    d.polygon([(w * 0.36, h * 0.56), (w * 0.40, h * 0.44), (w * 0.43, h * 0.56)], fill=(178, 105, 60))
    # smoke columns
    smoke = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smoke)
    for cx, cy, r in [(0.24, 0.34, 0.10), (0.29, 0.22, 0.12), (0.70, 0.36, 0.09), (0.74, 0.24, 0.11)]:
        sd.ellipse((w * (cx - r), h * (cy - r), w * (cx + r), h * (cy + r)), fill=(52, 44, 42, 140))
    smoke = smoke.filter(ImageFilter.GaussianBlur(5))
    im.alpha_composite(smoke)
    # drone
    cx, cy = w * 0.50, h * 0.20
    d.polygon([(cx - 52, cy), (cx, cy - 12), (cx + 52, cy), (cx, cy + 7)], fill=(32, 28, 28))
    d.line((cx - 34, cy + 7, cx - 34, cy + 18), fill=(32, 28, 28), width=3)
    d.line((cx + 34, cy + 7, cx + 34, cy + 18), fill=(32, 28, 28), width=3)
    d.line((cx, cy + 7, cx, cy + 20), fill=(32, 28, 28), width=3)
    d.ellipse((cx - 4, cy + 19, cx + 4, cy + 27), fill=(20, 18, 18))
    return im.convert("RGB")


def art_colombia(w, h):
    im = vgrad((w, h), (46, 40, 78), (120, 64, 88)).convert("RGBA")
    d = ImageDraw.Draw(im)
    glow_circle(im, (int(w * 0.50), int(h * 0.20)), int(h * 0.24), (240, 200, 150), 70)
    # street
    d.rectangle((0, int(h * 0.80), w, h), fill=(32, 32, 44))
    # storefront
    bx0, bx1 = w * 0.14, w * 0.86
    d.rectangle((bx0, h * 0.38, bx1, h * 0.80), fill=(226, 218, 200))
    d.rectangle((bx0, h * 0.38, bx1, h * 0.46), fill=(184, 60, 54))
    # awning
    for i in range(8):
        x0 = bx0 + (bx1 - bx0) * i / 8
        x1 = bx0 + (bx1 - bx0) * (i + 1) / 8
        col = (236, 228, 210) if i % 2 == 0 else (188, 62, 56)
        d.polygon([(x0, h * 0.46), (x1, h * 0.46), (x1 - 4, h * 0.52), (x0 + 4, h * 0.52)], fill=col)
    # windows and door
    d.rectangle((w * 0.20, h * 0.55, w * 0.42, h * 0.80), fill=(42, 54, 68))
    d.rectangle((w * 0.50, h * 0.55, w * 0.64, h * 0.80), fill=(42, 54, 68))
    d.rectangle((w * 0.70, h * 0.55, w * 0.80, h * 0.80), fill=(60, 46, 44))
    # reflection lines
    for x in (0.24, 0.30, 0.36, 0.54, 0.60):
        d.line((w * x, h * 0.57, w * x, h * 0.78), fill=(64, 82, 98), width=2)
    # police shield
    sx, sy = w * 0.50, h * 0.72
    d.polygon([(sx - 26, sy - 30), (sx + 26, sy - 30), (sx + 26, sy + 6),
               (sx, sy + 34), (sx - 26, sy + 6)], fill=(232, 226, 210))
    d.polygon([(sx - 20, sy - 24), (sx + 20, sy - 24), (sx + 20, sy + 2),
               (sx, sy + 26), (sx - 20, sy + 2)], fill=(37, 74, 124))
    star(d, sx, sy - 2, 11, (238, 206, 120))
    # helicopter
    hx, hy = w * 0.22, h * 0.20
    d.ellipse((hx - 18, hy - 9, hx + 18, hy + 9), fill=(24, 26, 34))
    d.rectangle((hx + 12, hy - 4, hx + 40, hy + 2), fill=(24, 26, 34))
    d.line((hx - 30, hy - 10, hx + 30, hy - 10), fill=(24, 26, 34), width=3)
    d.line((hx + 36, hy - 4, hx + 36, hy + 12), fill=(24, 26, 34), width=2)
    d.line((hx + 40, hy + 2, hx + 44, hy + 12), fill=(24, 26, 34), width=2)
    # spotlight
    spotlight = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(spotlight).polygon([(hx + 4, hy + 6), (w * 0.40, h * 0.80),
                                       (w * 0.60, h * 0.80)], fill=(255, 235, 170, 34))
    im.alpha_composite(spotlight.filter(ImageFilter.GaussianBlur(3)))
    return im.convert("RGB")


def art_china(w, h):
    im = vgrad((w, h), (8, 14, 34), (28, 36, 70)).convert("RGBA")
    d = ImageDraw.Draw(im)
    rnd = random.Random(23)
    for _ in range(80):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = 1 if rnd.random() < 0.8 else 2
        d.ellipse((x, y, x + r, y + r), fill=(210, 220, 240))
    # moon
    d.ellipse((w * 0.72, h * 0.12, w * 0.90, h * 0.30), fill=(234, 229, 210))
    d.ellipse((w * 0.75, h * 0.10, w * 0.93, h * 0.28), fill=(20, 27, 50))
    # launch pad
    d.rectangle((0, int(h * 0.84), w, h), fill=(18, 22, 30))
    d.polygon([(w * 0.18, h * 0.84), (w * 0.24, h * 0.74), (w * 0.44, h * 0.74),
               (w * 0.50, h * 0.84)], fill=(38, 44, 56))
    # rocket
    cx = w * 0.46
    top, bot = h * 0.16, h * 0.76
    body_w = w * 0.075
    d.polygon([(cx, top), (cx + body_w, top + h * 0.10), (cx + body_w, bot),
               (cx - body_w, bot), (cx - body_w, top + h * 0.10)], fill=(238, 236, 228))
    d.rectangle((cx - body_w, h * 0.30, cx + body_w, h * 0.34), fill=(190, 54, 48))
    d.rectangle((cx - body_w, h * 0.62, cx + body_w, h * 0.66), fill=(190, 54, 48))
    d.polygon([(cx - body_w, bot), (cx - body_w * 1.75, bot), (cx - body_w, h * 0.70)], fill=(200, 60, 52))
    d.polygon([(cx + body_w, bot), (cx + body_w * 1.75, bot), (cx + body_w, h * 0.70)], fill=(200, 60, 52))
    d.rectangle((cx - 6, h * 0.20, cx + 6, h * 0.28), fill=(70, 86, 100))
    # Pakistan badge
    d.ellipse((cx + 8, h * 0.40, cx + 32, h * 0.40 + 24), fill=(22, 92, 54))
    d.ellipse((cx + 16, h * 0.40 + 6, cx + 28, h * 0.40 + 18), fill=(238, 236, 226))
    d.ellipse((cx + 20, h * 0.40 + 5, cx + 32, h * 0.40 + 17), fill=(22, 92, 54))
    star(d, cx + 26, h * 0.40 + 5, 3, (238, 236, 226))
    # plume
    glow_circle(im, (cx, int(h * 0.82)), int(h * 0.26), (255, 180, 70), 170)
    for i, (col, sp) in enumerate([((255, 220, 120), 1.0), ((255, 160, 60), 0.72), ((240, 90, 40), 0.45)]):
        d.polygon([(cx - body_w * sp, bot), (cx, h * (0.92 + 0.04 * i)),
                   (cx + body_w * sp, bot)], fill=col)
    return im.convert("RGB")


def art_markets(w, h):
    im = vgrad((w, h), (43, 22, 27), (92, 34, 36)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # grid
    for i in range(1, 5):
        y = h * (0.20 + i * 0.13)
        d.line((0, y, w, y), fill=(120, 58, 56), width=1)
    # chart
    pts = [(0.05, 0.30), (0.14, 0.38), (0.22, 0.33), (0.30, 0.46), (0.38, 0.42),
           (0.46, 0.55), (0.54, 0.50), (0.62, 0.66), (0.70, 0.60), (0.78, 0.76), (0.88, 0.70)]
    poly = [(w * x, h * y) for x, y in pts]
    d.line(poly, fill=(248, 208, 120), width=4, joint="curve")
    for i, (x, y) in enumerate(pts):
        cx, cy = w * x, h * y
        col = (248, 208, 120) if i % 2 == 0 else (230, 120, 70)
        d.rectangle((cx - 4, cy - 8, cx + 4, cy + 8), fill=col)
    # down arrow
    ax, ay = w * 0.84, h * 0.40
    d.line((ax, ay, ax, ay + 60), fill=(240, 110, 90), width=6)
    d.polygon([(ax - 15, ay + 56), (ax + 15, ay + 56), (ax, ay + 82)], fill=(240, 110, 90))
    # chip
    chx, chy, s = w * 0.18, h * 0.70, 34
    d.rounded_rectangle((chx - s, chy - s, chx + s, chy + s), radius=6, fill=(36, 48, 42))
    d.rectangle((chx - s + 8, chy - s + 8, chx + s - 8, chy + s - 8), fill=(72, 98, 78))
    for i in range(4):
        d.line((chx - s - 8, chy - 18 + i * 12, chx - s, chy - 18 + i * 12), fill=(190, 170, 90), width=2)
        d.line((chx + s, chy - 18 + i * 12, chx + s + 8, chy - 18 + i * 12), fill=(190, 170, 90), width=2)
    d.text((chx, chy), "AI", font=BODY_B(18), fill=(226, 220, 200), anchor="mm")
    # containers
    for i, col in enumerate([(190, 74, 62), (52, 104, 120), (196, 150, 66)]):
        x = w * 0.64 + i * 26
        d.rectangle((x, h * 0.84, x + 22, h * 0.94), fill=col)
        d.line((x + 4, h * 0.85, x + 4, h * 0.93), fill=(30, 30, 30), width=1)
    return im.convert("RGB")


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

STORIES = [
    ("MIDDLE EAST", "HORMUZ TANKERS BURN", "Mines hit 2 tankers; Houthis say Saudi refinery struck", RED, art_hormuz),
    ("EUROPE", "DRONES STRIKE UKRAINE", "7 killed; Kyiv hits 3 refineries", BLUE, art_ukraine),
    ("AFRICA", "SUDAN DRONE STRIKES", "19 civilians killed in Damazin", AMBER, art_sudan),
    ("AMERICAS", "CARTAGENA SIEGE ENDS", "All hostages freed; captor killed", TEAL, art_colombia),
    ("ASIA", "SHENZHOU-24 LIFTS OFF", "First Pakistani astronaut in orbit", INDIGO, art_china),
    ("WORLD ECONOMY", "TARIFFS SINK MARKETS", "Nasdaq −3%; Nvidia −8%", OLIVE, art_markets),
]


def main(out="entry.png"):
    base = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(base)

    # subtle paper wash and halftone corners
    wash = vgrad((W, H), (250, 246, 238), (236, 229, 216)).convert("RGBA")
    base.alpha_composite(wash)
    d = ImageDraw.Draw(base)
    rnd = random.Random(5)
    for _ in range(5200):
        x, y = rnd.randrange(W), rnd.randrange(H)
        edge = min(x, y, W - x, H - y) / (W * 0.5)
        if rnd.random() > edge * 0.9:
            d.point((x, y), fill=(214, 206, 192))

    margin = 38

    # header
    d.rectangle((margin, 34, margin + 44, 44), fill=RED)
    d.text((margin + 56, 28), "THE DAY IN WORLD NEWS", font=BODY_SB(19), fill=RED)
    d.text((W - margin, 28), "WEDNESDAY", font=BODY_SB(19), fill=MUTED, anchor="ra")

    date_f = font("bahnschrift.ttf", 88, "Bold Condensed")
    d.text((W / 2, 96), "25 NOVEMBER 2026", font=date_f, fill=INK, anchor="mm")

    d.line((margin, 140, W - margin, 140), fill=INK, width=3)
    d.line((margin, 147, W - margin, 147), fill=RULE, width=1)

    # grid
    cols, rows = 3, 2
    gap = 16
    top = 164
    bottom = 908
    card_w = (W - margin * 2 - gap * (cols - 1)) // cols
    card_h = (bottom - top - gap * (rows - 1)) // rows

    head_f = HEAD(31)
    sub_f = BODY(17)
    region_f = BODY_SB(15)

    for idx, (region, headline, subline, accent, art_fn) in enumerate(STORIES):
        r, c = divmod(idx, cols)
        x0 = margin + c * (card_w + gap)
        y0 = top + r * (card_h + gap)
        x1, y1 = x0 + card_w, y0 + card_h

        # card
        d.rounded_rectangle((x0, y0, x1, y1), radius=9, fill=CARD, outline=(216, 207, 192), width=1)
        d.rounded_rectangle((x0, y0, x1, y0 + 7), radius=4, fill=accent)

        # region
        d.ellipse((x0 + 16, y0 + 20, x0 + 24, y0 + 28), fill=accent)
        d.text((x0 + 32, y0 + 14), region, font=region_f, fill=accent)

        # art
        art_box = (x0 + 14, y0 + 44, x1 - 14, y0 + 44 + 176)
        paste_art(base, art_box, art_fn(art_box[2] - art_box[0], art_box[3] - art_box[1]), radius=7)

        # rule and headline
        ty = art_box[3] + 14
        d.line((x0 + 14, ty - 3, x0 + 14 + 40, ty - 3), fill=accent, width=3)
        lines = wrap(d, headline, head_f, card_w - 28)
        if len(lines) > 2:
            lines = lines[:2]
        for i, line in enumerate(lines):
            d.text((x0 + 14, ty + 6 + i * 34), line, font=head_f, fill=INK)
        sy = ty + 6 + len(lines) * 34 + 2
        for i, line in enumerate(wrap(d, subline, sub_f, card_w - 28)[:3]):
            d.text((x0 + 14, sy + i * 21), line, font=sub_f, fill=MUTED)

    # footer
    fy0, fy1 = 920, 996
    d.rounded_rectangle((margin, fy0, W - margin, fy1), radius=7, fill=INK)
    d.text((margin + 18, fy0 + 10), "ALSO ON THE DAY", font=BODY_SB(14), fill=AMBER)
    tick1 = "Huawei convicted of fraud in US  ·  Solomon Islands–Australia security pact  ·  Pope Leo XIV warns on climate"
    tick2 = "Senegal reinstated as AFCON champions  ·  Israel kills Hamas security chief in Gaza"
    d.text((margin + 18, fy0 + 31), tick1, font=BODY(14), fill=(232, 226, 214))
    d.text((margin + 18, fy0 + 51), tick2, font=BODY(14), fill=(232, 226, 214))

    # hairline frame
    d.rectangle((0, 0, W - 1, H - 1), outline=(200, 191, 176), width=2)

    out_im = add_grain(base.convert("RGB"), 6)
    out_im.save(out, "PNG", optimize=True)
    print("wrote", out, out_im.size)


if __name__ == "__main__":
    main()

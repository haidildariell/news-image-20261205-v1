"""News image for Saturday 5 December 2026.

Draws a one-page newspaper front page (1024x1024 PNG) from scratch:
masthead with the date, a hero scene of Fort Hood at dawn, eleven
illustrated story cards from every region, a timeline strip, a
day-in-numbers strip and an also-today strip.

Python 3.13 standard library only. No network, no file reads, no
randomness, no timestamps: two runs write identical bytes.
Output goes to MAKEFUN_OUTPUT_DIR or /output.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (22, 33, 62)
NAVY2 = (30, 45, 86)
GOLD = (198, 160, 60)
RED = (178, 44, 36)
GREY = (74, 74, 74)
WHITE = (255, 255, 255)
CARD_LINE = (205, 200, 185)

# 5x7 pixel font. Each glyph is 7 rows of 5 bits ("1" = ink).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "~": ("00000", "00000", "00000", "01101", "10110", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "`": ("01000", "00100", "00010", "00000", "00000", "00000", "00000"),
    "{": ("00110", "01000", "01000", "11100", "01000", "01000", "00110"),
    "}": ("01100", "00010", "00010", "00111", "00010", "00010", "01100"),
}

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def polyline(points, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], c)


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)


def triangle(p, q, r, c):
    pts = sorted([p, q, r], key=lambda t: t[1])
    (ax, ay), (bx, by), (cx, cy) = pts

    def interp(y, s, t):
        if t[1] == s[1]:
            return float(s[0])
        return s[0] + (t[0] - s[0]) * (y - s[1]) / (t[1] - s[1])

    for y in range(ay, cy + 1):
        if y < by:
            xa = interp(y, (ax, ay), (bx, by))
            xb = interp(y, (ax, ay), (cx, cy))
        else:
            xa = interp(y, (bx, by), (cx, cy))
            xb = interp(y, (ax, ay), (cx, cy))
        x0 = int(min(xa, xb))
        x1 = int(max(xa, xb))
        rect(x0, y, x1 - x0 + 1, 1, c)


# ---------------------------------------------------------------- text

def text_w(s, scale):
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color, bold=False):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            g = FONT[" "]
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        rect(cx + col * scale + 1, y + row * scale, scale, scale, color)
        cx += 6 * scale


def draw_center(x, y, w, s, scale, color, bold=False):
    tw = text_w(s, scale)
    draw_text(x + (w - tw) // 2, y, s, scale, color, bold)


def wrap(s, scale, max_w):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- scenes

def scene_kim(x, y, w, h):
    rect(x, y, w, h, (214, 226, 232))
    disc(x + w - 30, y + 10, 7, (250, 220, 130))
    for bx, bw, bh in ((w // 4, 26, 14), (w // 4 + 40, 20, 18), (w // 2 + 60, 24, 15)):
        rect(x + bx, y + h - 12 - bh, bw, bh, (150, 158, 165))
    rect(x, y + h - 12, w, 12, (150, 90, 50))
    for fx in range(4, w - 8, 16):
        rect(x + fx, y + h - 17, 8, 5, (120, 70, 40))
    rect(x + w // 2 + 8, y + h - 28, 20, 16, (120, 70, 40))
    triangle((x + w // 2 + 6, y + h - 28), (x + w // 2 + 18, y + h - 34),
             (x + w // 2 + 30, y + h - 28), (120, 70, 40))
    for fx in (18, 44):
        vline(x + fx, y + 4, h - 16, (90, 90, 90))
        rect(x + fx + 1, y + 4, 16, 9, (178, 44, 36))
        disc(x + fx + 6, y + 8, 2, (250, 210, 90))


def scene_gaza(x, y, w, h):
    rect(x, y, w, h, (170, 178, 184))
    for cx, r in ((60, 11), (92, 13), (128, 10), (205, 12), (245, 10)):
        disc(x + cx, y + 8, r, (118, 126, 134))
    for rx in range(12, w - 6, 24):
        line(x + rx, y + 15, x + rx - 5, y + 25, (90, 130, 180))
    for tx in (24, 110, 196, 268):
        triangle((x + tx, y + h), (x + tx + 22, y + h - 17), (x + tx + 44, y + h),
                 (210, 190, 150))
        rect(x + tx + 20, y + h - 6, 4, 6, (90, 80, 70))
    rect(x, y + h - 4, w, 4, (120, 160, 200))


def scene_sarov(x, y, w, h):
    rect(x, y, w, h, (40, 40, 52))
    cx = x + int(w * 0.72)
    disc(cx, y + 13, 12, (240, 120, 40))
    disc(cx, y + 13, 7, (250, 200, 80))
    triangle((cx - 4, y + 1), (cx, y - 4), (cx + 4, y + 1), (240, 120, 40))
    triangle((cx - 16, y + 11), (cx - 22, y + 13), (cx - 16, y + 15), (240, 120, 40))
    for sx, r in ((cx - 14, 5), (cx + 12, 6), (cx + 2, 4)):
        disc(sx, y + 4, r, (110, 110, 118))
    rect(x + 12, y + h - 16, 64, 16, (95, 95, 100))
    for wx in (20, 36, 52):
        rect(x + wx, y + h - 12, 5, 4, (250, 210, 90))
    for fx in range(90, w - 6, 18):
        vline(x + fx, y + h - 10, 10, (20, 20, 26))


def scene_kyiv(x, y, w, h):
    rect(x, y, w, h, (24, 32, 58))
    for bx, bw, bh in ((12, 50, 19), (72, 44, 25), (126, 56, 17), (192, 48, 23), (250, 42, 17)):
        rect(x + bx, y + h - bh, bw, bh, (16, 20, 34))
    for wx, wy in ((20, h - 14), (36, h - 10), (80, h - 18), (98, h - 12),
                   (140, h - 12), (160, h - 8), (200, h - 16), (220, h - 10),
                   (258, h - 12), (272, h - 8)):
        rect(x + wx, y + wy, 4, 3, (250, 210, 90))
    ex = x + int(w * 0.86)
    disc(ex, y + 10, 9, (240, 120, 40))
    disc(ex, y + 10, 5, (250, 200, 80))
    disc(ex - 12, y + 3, 5, (110, 110, 118))
    disc(ex + 8, y + 2, 4, (110, 110, 118))
    triangle((x + 80, y + h - 25), (x + 150, y + 2), (x + 165, y + 4),
             (200, 200, 210))


def scene_hormuz(x, y, w, h):
    rect(x, y, w, h, (170, 205, 230))
    disc(x + w - 34, y + 9, 7, (250, 235, 170))
    rect(x, y + int(h * 0.55), w, h - int(h * 0.55), (30, 110, 170))
    for wx in (30, 120, 210, 280):
        hline(x + wx, y + int(h * 0.68), 26, (200, 225, 240))
        hline(x + wx + 12, y + int(h * 0.82), 20, (200, 225, 240))
    jx = x + int(w * 0.28)
    triangle((jx, y + 12), (jx + 36, y + 16), (jx, y + 20), (90, 95, 100))
    triangle((jx + 8, y + 16), (jx + 16, y + 6), (jx + 20, y + 16), (90, 95, 100))
    triangle((jx + 8, y + 16), (jx + 16, y + 26), (jx + 20, y + 16), (90, 95, 100))
    bx = x + int(w * 0.68)
    rect(bx, y + int(h * 0.62), 34, 7, (240, 240, 240))
    vline(bx + 24, y + int(h * 0.62) - 10, 10, (200, 200, 200))
    disc(bx + 24, y + int(h * 0.62) - 12, 2, (240, 120, 40))


def scene_nvidia(x, y, w, h):
    rect(x, y, w, h, (16, 24, 16))
    polyline([(x + 12, y + 26), (x + 30, y + 18), (x + 52, y + 24), (x + 74, y + 12)],
             (240, 90, 60))
    cx = x + w // 2 - 15
    rect(cx, y + 7, 30, 23, (46, 160, 80))
    rect(cx + 8, y + 13, 14, 11, (20, 90, 45))
    for px in range(cx - 6, cx + 32, 8):
        rect(px, y + 3, 4, 4, (120, 200, 140))
        rect(px, y + 30, 4, 4, (120, 200, 140))
    for py in range(y + 11, y + 27, 8):
        rect(cx - 6, py, 4, 4, (120, 200, 140))
        rect(cx + 30, py, 4, 4, (120, 200, 140))
    ax = x + w - 28
    vline(ax, y + 8, 16, (240, 90, 60))
    triangle((ax - 6, y + 24), (ax, y + 32), (ax + 6, y + 24), (240, 90, 60))


def scene_rbi(x, y, w, h):
    rect(x, y, w, h, (240, 232, 210))
    triangle((x + 12, y + h - 14), (x + 66, y + h - 30), (x + 120, y + h - 14),
             (255, 255, 255))
    rect(x + 12, y + h - 14, 108, 4, (255, 255, 255))
    for cx in (20, 46, 72, 98):
        rect(x + cx, y + h - 26, 8, 12, (255, 255, 255))
    rect(x + 10, y + h - 10, 112, 10, (200, 190, 170))
    ax = x + w - 88
    triangle((ax, y + 24), (ax + 7, y + 10), (ax + 14, y + 24), (30, 140, 60))
    rect(ax + 5, y + 24, 5, 10, (30, 140, 60))
    draw_text(x + w - 66, y + 8, "6%", 3, RED, bold=True)


def scene_parliament(x, y, w, h):
    rect(x, y, w, h, (220, 228, 235))
    cx = x + w // 2
    rect(x + 30, y + h - 16, w - 60, 16, (198, 164, 110))
    disc(cx, y + h - 16, 17, (170, 135, 85))
    vline(cx, y + h - 40, 10, (90, 90, 90))
    rect(cx + 1, y + h - 40, 15, 3, (220, 120, 40))
    rect(cx + 1, y + h - 37, 15, 3, (255, 255, 255))
    rect(cx + 1, y + h - 34, 15, 3, (30, 140, 60))
    for colx in range(44, w - 44, 26):
        rect(x + colx, y + h - 14, 5, 14, (245, 240, 225))


def scene_chess(x, y, w, h):
    rect(x, y, w, h, (232, 226, 210))
    bx = x + w // 2 - 48
    for row in range(3):
        for col in range(8):
            c = (30, 30, 30) if (row + col) % 2 == 0 else (240, 235, 220)
            rect(bx + col * 12, y + 1 + row * 12, 12, 12, c)
    for kx, col in ((x + 34, WHITE), (x + w - 46, (30, 30, 30))):
        rect(kx, y + 27, 22, 8, col)
        rect(kx + 7, y + 15, 8, 12, col)
        disc(kx + 11, y + 12, 6, col)
        vline(kx + 11, y + 2, 8, GOLD)
        hline(kx + 8, y + 5, 7, GOLD)


def scene_aid(x, y, w, h):
    # Horn of Africa aid: grain sacks, a UN blue flag, sun over dry land.
    rect(x, y, w, h, (238, 222, 190))
    disc(x + w - 34, y + 10, 8, (250, 200, 80))
    # UN flag on a pole.
    vline(x + 26, y + 6, 26, (90, 90, 90))
    rect(x + 27, y + 6, 30, 16, (0, 90, 180))
    disc(x + 42, y + 14, 5, WHITE)
    for dx, dy in ((-3, -2), (3, -2), (0, 3)):
        disc(x + 42 + dx, y + 14 + dy, 1, (0, 90, 180))
    # Dry cracked ground.
    rect(x, y + h - 10, w, 10, (196, 158, 108))
    polyline([(x + 90, y + h - 10), (x + 96, y + h - 5), (x + 88, y + h - 1)],
             (150, 110, 70))
    polyline([(x + 210, y + h - 10), (x + 204, y + h - 4), (x + 214, y + h - 1)],
             (150, 110, 70))
    # Stacked grain sacks with tied tops.
    sack = (205, 185, 140)
    tie = (170, 145, 95)
    for sx in (150, 196, 242):
        rect(x + sx, y + h - 22, 42, 12, sack)
        triangle((x + sx + 14, y + h - 22), (x + sx + 21, y + h - 28),
                 (x + sx + 28, y + h - 22), tie)
        hline(x + sx + 6, y + h - 16, 30, tie)
    for sx in (173, 219):
        rect(x + sx, y + h - 34, 42, 12, sack)
        triangle((x + sx + 14, y + h - 34), (x + sx + 21, y + h - 40),
                 (x + sx + 28, y + h - 34), tie)


def scene_miners(x, y, w, h):
    rect(x, y, w, h, (200, 190, 170))
    triangle((x, y + h), (x + w // 2, y + 2), (x + w, y + h), (120, 85, 55))
    cx = x + w // 2
    rect(cx - 14, y + h - 16, 28, 16, (15, 12, 10))
    disc(cx, y + h - 16, 14, (15, 12, 10))
    for hx in (28, w - 28):
        disc(x + hx, y + h - 8, 6, (240, 200, 40))
        disc(x + hx, y + h - 10, 2, (255, 250, 200))


# ---------------------------------------------------------------- layout

CARDS = [
    ("ASIA", (178, 44, 36), "KIM WRAPS UP CHINA VISIT",
     "KIM ENDS STATE VISIT AFTER TALKS WITH XI IN BEIJING.", scene_kim),
    ("MIDDLE EAST", (90, 110, 90), "RAINS FLOOD GAZA CAMPS",
     "WINTER RAIN SWAMPS GAZA DISPLACEMENT CAMPS.", scene_gaza),
    ("RUSSIA", (120, 60, 60), "BLAST KILLS 5 AT SAROV",
     "FIRE AT SAROV CENTRE KILLS FIVE. NO RADIATION RISK.", scene_sarov),
    ("UKRAINE", (40, 70, 140), "STRIKES KILL 25 IN KYIV",
     "AIRSTRIKES KILL 25. GERMAN EMBASSY DAMAGED.", scene_kyiv),
    ("DEFENCE", (30, 90, 130), "F-16 DOWN OVER HORMUZ",
     "JET DOWN OVER HORMUZ. PILOT RESCUED BY DRONE.", scene_hormuz),
    ("MARKETS", (30, 140, 60), "NVIDIA MISSES SEC DEADLINE",
     "CHIPMAKER MISSES FILING DEADLINE AMID CEO PROBE.", scene_nvidia),
    ("INDIA", (200, 120, 30), "RBI HIKES RATE TO 6%",
     "RESERVE BANK LIFTS REPO RATE BY HALF A POINT.", scene_rbi),
    ("INDIA", (200, 120, 30), "WOMEN'S QUOTA PASSES",
     "RAJYA SABHA CLEARS WOMEN'S RESERVATION BILL.", scene_parliament),
    ("SPORT", (140, 60, 140), "GUKESH DRAWS GAME 8",
     "CHAMPION DRAWS WITH SINDAROV, STILL TRAILS.", scene_chess),
    ("AFRICA", (0, 90, 180), "UN SEEKS $2.8B FOR HORN",
     "UN APPEALS FOR $2.8B TO FIGHT HUNGER AND FAMINE RISK IN THE HORN OF AFRICA.",
     scene_aid),
    ("PAKISTAN", (60, 100, 90), "11 MINERS SHOT DEAD",
     "ELEVEN COAL MINERS KILLED DAYS AFTER A SECURITY PROMISE TO WORKERS.",
     scene_miners),
]


def draw_masthead():
    rect(0, 0, W, 96, NAVY)
    rect(0, 92, W, 4, GOLD)
    draw_center(0, 18, W, "SATURDAY, 5 DECEMBER 2026", 4, WHITE, bold=True)
    draw_center(0, 58, W, "THE DAY'S NEWS IN ONE IMAGE", 2, GOLD, bold=True)
    disc(316, 65, 4, GOLD)
    disc(708, 65, 4, GOLD)


def draw_hero():
    # Dawn sky bands, sun, flag, base silhouettes.
    bands = [(43, 32, 72), (74, 48, 86), (120, 62, 84), (176, 84, 66),
             (222, 128, 66), (240, 166, 80), (247, 200, 110)]
    for i, c in enumerate(bands):
        rect(0, 96 + i * 19, W, 19, c)
    disc(720, 200, 42, (250, 200, 110))
    disc(720, 200, 27, (255, 236, 170))
    for bx, by in ((300, 130), (342, 120), (384, 140)):
        line(bx - 8, by + 4, bx, by, (30, 26, 40))
        line(bx, by, bx + 8, by + 4, (30, 26, 40))
    rect(0, 229, W, 35, (38, 32, 28))
    # Flag pole and flag.
    rect(148, 128, 4, 101, (220, 220, 220))
    for i in range(7):
        rect(152, 130 + i * 4, 84, 4, RED if i % 2 == 0 else WHITE)
    rect(152, 130, 34, 16, NAVY2)
    for dx in (5, 13, 21, 29):
        for dy in (4, 11):
            disc(152 + dx, 130 + dy, 1, WHITE)
    # Base buildings.
    dark = (28, 26, 30)
    for bx, by, bw, bh in ((420, 200, 90, 29), (520, 188, 70, 41),
                           (600, 208, 110, 21), (730, 196, 60, 33),
                           (820, 210, 90, 19), (920, 192, 80, 37)):
        rect(bx, by, bw, bh, dark)
    for wx, wy in ((436, 208), (460, 214), (536, 196), (560, 204), (616, 212),
                   (660, 214), (744, 204), (836, 214), (936, 200), (960, 208)):
        rect(wx, wy, 5, 4, (250, 210, 90))
    # Water tower.
    rect(860, 168, 44, 20, dark)
    line(866, 188, 860, 229, dark)
    line(898, 188, 904, 229, dark)
    # Guard tower.
    rect(330, 190, 26, 39, dark)
    triangle((326, 190), (343, 176), (360, 190), dark)
    rect(338, 198, 10, 6, (250, 210, 90))
    # Fence.
    rect(0, 246, W, 3, (20, 18, 16))
    for fx in range(20, W, 46):
        rect(fx, 238, 3, 24, (20, 18, 16))
    # Headline band.
    rect(0, 264, W, 128, NAVY)
    draw_center(0, 274, W, "FORT HOOD, TEXAS", 2, GOLD, bold=True)
    draw_center(0, 294, W, "FIRING SQUAD AT FORT HOOD", 5, WHITE, bold=True)
    draw_center(0, 332, W, "FIRST MILITARY EXECUTION IN 65 YEARS", 3, GOLD, bold=True)
    deck = ("THE SUPREME COURT CLEARED THE WAY FRIDAY. NIDAL HASAN, WHO KILLED "
            "13 AT THE BASE IN 2009, IS SET TO DIE BY FIRING SQUAD AT 1 P.M. CT TODAY.")
    lines = wrap(deck, 2, 960)
    for i, ln in enumerate(lines):
        draw_center(0, 360 + i * 15, W, ln, 2, WHITE)


def draw_card(x, y, w, h, card, big=False):
    region, chip_c, headline, deck, scene = card
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 1, CARD_LINE)
    rect(x, y + h - 1, w, 1, CARD_LINE)
    rect(x, y, 1, h, CARD_LINE)
    rect(x + w - 1, y, 1, h, CARD_LINE)
    sh = 42 if big else 37
    scene(x + 1, y + 1, w - 2, sh)
    chip_y = y + sh + 5
    chip_w = text_w(region, 2) + 12
    rect(x + 8, chip_y, chip_w, 16, chip_c)
    draw_text(x + 14, chip_y + 1, region, 2, WHITE, bold=True)
    hl_scale = 3 if big else 2
    hl_y = chip_y + 21
    hlines = wrap(headline, hl_scale, w - 16)
    for i, ln in enumerate(hlines):
        draw_text(x + 8, hl_y + i * (7 * hl_scale + 2), ln, hl_scale, INK, bold=True)
    deck_y = hl_y + len(hlines) * (7 * hl_scale + 2) + 5
    dlines = wrap(deck, 2, w - 16)
    for i, ln in enumerate(dlines):
        draw_text(x + 8, deck_y + i * 14, ln, 2, GREY)


def draw_strips():
    # Timeline: only the one verified clock time of the day.
    rect(0, 908, W, 34, NAVY)
    draw_text(14, 918, "TIMELINE", 2, GOLD, bold=True)
    draw_text(140, 918, "19:00 GMT - FIRING SQUAD AT FORT HOOD", 2, WHITE, bold=True)
    # Day in numbers.
    rect(0, 942, W, 44, (232, 214, 160))
    draw_center(0, 948, W,
                "65 YEARS SINCE THE LAST MILITARY EXECUTION \u2022 13 KILLED IN 2009 \u2022 5 DEAD AT SAROV",
                2, INK, bold=True)
    draw_center(0, 965, W,
                "25 KILLED IN KYIV \u2022 $2.8B UN APPEAL FOR THE HORN OF AFRICA \u2022 6% REPO RATE IN INDIA",
                2, INK, bold=True)
    # Also today.
    rect(0, 986, W, 38, (228, 224, 212))
    also = ("ALSO TODAY: WMO: EL NINO COULD RUN INTO 2027 \u2022 MACRON URGES FIRMS "
            "TO KEEP HIRING THE YOUNG \u2022 BURKINA FASO, MALI AND NIGER PLAN TO QUIT THE ICC")
    lines = wrap(also, 2, 996)
    for i, ln in enumerate(lines):
        draw_text(14, 990 + i * 15, ln, 2, INK)


def draw_page():
    rect(0, 0, W, H, PAPER)
    draw_masthead()
    draw_hero()
    for i, card in enumerate(CARDS):
        if i < 9:
            row, col = divmod(i, 3)
            cx = 10 + col * 337
            cy = 400 + row * 128
            draw_card(cx, cy, 329, 124, card, big=False)
        else:
            cx = 10 + (i - 9) * 506
            cy = 400 + 3 * 128
            draw_card(cx, cy, 498, 124, card, big=True)
    draw_strips()


# ---------------------------------------------------------------- PNG

def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += buf[yy * W * 3:(yy + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    draw_page()
    write_png(os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()

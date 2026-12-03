#!/usr/bin/env python3
"""Thursday 3 December 2026 - front page of the world in one image.

Draws a newspaper front page (31 stories, 12 regions, 13 drawn scenes,
world map with numbered pins) with a hand-built 5x7 bitmap font and a
small PNG encoder. Python 3.13 standard library only: os, struct, zlib.
No network, no outside files, no randomness, no clock. Two runs write
byte-identical output to MAKEFUN_OUTPUT_DIR/entry.png (1024x1024).
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (22, 22, 28)
NAVY = (16, 32, 64)
NAVY2 = (28, 52, 96)
RED = (176, 32, 32)
BLUE = (30, 90, 168)
GREEN = (34, 120, 60)
AMBER = (178, 128, 16)
PURPLE = (108, 58, 148)
GREY = (120, 118, 112)
LINE = (150, 146, 136)
LIGHT = (232, 228, 216)
SKY = (168, 205, 232)
SEA = (96, 148, 196)
SAND = (224, 200, 150)
WHITE = (255, 255, 255)
BLACK = (10, 10, 14)
GOLD = (214, 164, 32)
BROWN = (122, 84, 48)
ORANGE = (224, 110, 30)
PINK = (232, 170, 170)

BADGE_FILL = {
    "CONFIRMED": GREEN,
    "REPORTED": AMBER,
    "OFFICIAL": BLUE,
    "CLAIM": RED,
    "FORECAST": PURPLE,
}

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, "1" = on. Written fresh for this page.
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
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")
OVERFLOW = [0]


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    """Draw upper-case text; unknown glyphs render blank."""
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, BLANK)
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == "1":
                    fill_rect(cv, cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_center(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        if cur == "":
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur = cur + " " + wd
        else:
            lines.append(cur)
            cur = wd
    if cur != "":
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, max_lines):
    lines = wrap(s.upper(), max_chars)[:max_lines]
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * 9 * scale, ln, scale, color)
    return y + len(lines) * 9 * scale


# ---------------------------------------------------------------- canvas
def new_canvas():
    cv = bytearray(W * H * 3)
    for i in range(0, len(cv), 3):
        cv[i] = PAPER[0]
        cv[i + 1] = PAPER[1]
        cv[i + 2] = PAPER[2]
    return cv


def set_px(cv, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        cv[i] = color[0]
        cv[i + 1] = color[1]
        cv[i + 2] = color[2]


def fill_rect(cv, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            cv[i] = color[0]
            cv[i + 1] = color[1]
            cv[i + 2] = color[2]


def rect_border(cv, x, y, w, h, color, t=1):
    fill_rect(cv, x, y, w, t, color)
    fill_rect(cv, x, y + h - t, w, t, color)
    fill_rect(cv, x, y, t, h, color)
    fill_rect(cv, x + w - t, y, t, h, color)


def hline(cv, x0, x1, y, color, t=1):
    fill_rect(cv, x0, y, x1 - x0, t, color)


def vline(cv, x, y0, y1, color, t=1):
    fill_rect(cv, x, y0, t, y1 - y0, color)


def draw_line(cv, x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        fill_rect(cv, x, y, t, t, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_circle(cv, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cv, cx - dx, cy + dy, 2 * dx + 1, 1, color)


def fill_tri(cv, x0, y0, x1, y1, x2, y2, color):
    minx = max(0, min(x0, x1, x2))
    maxx = min(W - 1, max(x0, x1, x2))
    miny = max(0, min(y0, y1, y2))
    maxy = min(H - 1, max(y0, y1, y2))
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if d == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
            c = 1 - a - b
            if a >= 0 and b >= 0 and c >= 0:
                set_px(cv, xx, yy, color)


def fill_poly(cv, pts, color):
    if len(pts) < 3:
        return
    miny = max(0, min(p[1] for p in pts))
    maxy = min(H - 1, max(p[1] for p in pts))
    n = len(pts)
    for yy in range(miny, maxy + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                if y1 != y0:
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            fill_rect(cv, int(xs[k]), yy, max(1, int(xs[k + 1]) - int(xs[k])), 1, color)


# ---------------------------------------------------------------- PNG out
def png_bytes(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(cv[y * stride:(y + 1) * stride])
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", comp)
        + chunk(b"IEND", b"")
    )


def badge(cv, x, y, name, scale=1):
    w = text_w(name, scale) + 8 * scale
    h = 9 * scale + 4
    fill_rect(cv, x, y, w, h, BADGE_FILL[name])
    draw_text(cv, x + 4 * scale, y + 2, name, scale, WHITE)
    return w

# ---------------------------------------------------------------- scenes
# Each painter draws one flat-colour scene inside box (x, y, w, h).


def scene_kyiv(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (44, 52, 78))
    # skyline
    fill_rect(cv, x + 4, y + h - 26, 22, 26, (20, 22, 34))
    fill_rect(cv, x + 30, y + h - 36, 18, 36, (20, 22, 34))
    fill_rect(cv, x + 52, y + h - 22, 26, 22, (20, 22, 34))
    fill_rect(cv, x + 82, y + h - 32, 16, 32, (20, 22, 34))
    # lit windows
    for wx in (8, 14, 34, 40, 58, 66, 86, 92):
        fill_rect(cv, x + wx, y + h - 18, 2, 3, GOLD)
    # blast burst + smoke
    fill_circle(cv, x + w - 26, y + 16, 9, ORANGE)
    fill_circle(cv, x + w - 26, y + 16, 5, GOLD)
    fill_circle(cv, x + w - 40, y + 10, 6, (120, 118, 116))
    fill_circle(cv, x + w - 50, y + 8, 4, (150, 148, 142))
    # flag of Ukraine: blue over yellow
    fill_rect(cv, x + w - 58, y + h - 12, 16, 4, (0, 90, 180))
    fill_rect(cv, x + w - 58, y + h - 8, 16, 4, (255, 210, 0))
    # ground line
    hline(cv, x, x + w, y + h - 2, INK, 2)


def scene_boat(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, SKY)
    fill_circle(cv, x + w - 16, y + 10, 7, GOLD)
    # sea bands
    fill_rect(cv, x, y + h - 22, w, 22, SEA)
    fill_rect(cv, x, y + h - 14, w, 6, (70, 120, 175))
    # waves
    for wx in range(0, w, 18):
        draw_line(cv, x + wx, y + h - 20, x + wx + 8, y + h - 16, WHITE, 2)
    # hull, tilted
    fill_poly(cv, [(x + 12, y + h - 26), (x + w - 14, y + h - 34),
                  (x + w - 22, y + h - 20), (x + 20, y + h - 16)], BROWN)
    # mast + sail
    draw_line(cv, x + w // 2, y + h - 30, x + w // 2, y + 12, INK, 2)
    fill_tri(cv, x + w // 2 + 2, y + 14, x + w // 2 + 2, y + h - 32,
             x + w - 20, y + h - 32, WHITE)
    # people dots on hull
    for px in (22, 34, 46):
        fill_circle(cv, x + px, y + h - 28, 2, INK)


def scene_train(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (214, 228, 238))
    # port cranes
    draw_line(cv, x + 10, y + 8, x + 10, y + h - 24, GREY, 3)
    draw_line(cv, x + 10, y + 8, x + 34, y + 18, GREY, 2)
    draw_line(cv, x + w - 14, y + 12, x + w - 14, y + h - 24, GREY, 3)
    draw_line(cv, x + w - 14, y + 12, x + w - 38, y + 22, GREY, 2)
    # containers
    fill_rect(cv, x + 8, y + h - 24, 18, 10, RED)
    fill_rect(cv, x + 28, y + h - 24, 18, 10, BLUE)
    fill_rect(cv, x + w - 28, y + h - 24, 18, 10, GREEN)
    # train body
    fill_rect(cv, x + w // 2 - 34, y + h - 44, 68, 22, (28, 90, 48))
    fill_rect(cv, x + w // 2 - 34, y + h - 44, 68, 5, GOLD)
    for wx in range(w // 2 - 28, w // 2 + 30, 10):
        fill_rect(cv, x + wx, y + h - 36, 6, 8, SKY)
    # wheels + track
    for wx in (w // 2 - 24, w // 2 - 2, w // 2 + 18):
        fill_circle(cv, x + wx, y + h - 20, 4, INK)
    hline(cv, x, x + w, y + h - 14, INK, 2)
    hline(cv, x, x + w, y + h - 10, INK, 1)


def scene_climate(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (226, 240, 244))
    # globe
    fill_circle(cv, x + 26, y + h // 2, 20, SEA)
    fill_circle(cv, x + 20, y + h // 2 - 6, 5, GREEN)
    fill_circle(cv, x + 32, y + h // 2 + 6, 6, GREEN)
    fill_circle(cv, x + 30, y + h // 2 - 10, 3, GREEN)
    # thermometer
    fill_rect(cv, x + w - 30, y + 6, 8, h - 20, WHITE)
    rect_border(cv, x + w - 30, y + 6, 8, h - 20, INK, 1)
    fill_rect(cv, x + w - 28, y + 8, 4, h - 24, RED)
    fill_circle(cv, x + w - 26, y + h - 12, 7, RED)
    # rising arrow
    draw_line(cv, x + w - 52, y + h - 16, x + w - 40, y + 10, RED, 3)
    fill_tri(cv, x + w - 46, y + 6, x + w - 34, y + 6, x + w - 40, y + 16, RED)


def scene_clipper(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (12, 14, 28))
    # stars
    for sx, sy in ((8, 8), (22, 16), (w - 12, 10), (w - 30, 22), (14, h - 10), (w - 8, h - 14)):
        fill_rect(cv, x + sx, y + sy, 2, 2, WHITE)
    # earth arc bottom: cap stays inside the box, spill below is wiped
    fill_circle(cv, x + 34, y + h + 20, 36, (30, 90, 180))
    fill_circle(cv, x + 30, y + h + 16, 32, (60, 140, 210))
    fill_rect(cv, x, y + h, w, 40, PAPER)
    # dotted trajectory
    for i in range(0, 7):
        tx = x + 18 + i * 8
        ty = y + h - 30 - i * 3
        fill_rect(cv, tx, ty, 3, 3, GOLD)
    # probe: gold panels + body
    fill_rect(cv, x + w - 52, y + 14, 26, 6, GOLD)
    fill_rect(cv, x + w - 52, y + 34, 26, 6, GOLD)
    fill_rect(cv, x + w - 44, y + 18, 10, 18, WHITE)
    draw_line(cv, x + w - 52, y + 17, x + w - 44, y + 17, INK, 1)
    draw_line(cv, x + w - 52, y + 37, x + w - 44, y + 37, INK, 1)
    # dish
    fill_tri(cv, x + w - 30, y + 20, x + w - 30, y + 34, x + w - 20, y + 27, (200, 200, 205))


def scene_court(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (236, 230, 216))
    # courthouse columns
    for cx in (8, 26, 44, 62):
        fill_rect(cv, x + cx, y + 10, 6, h - 30, WHITE)
    fill_rect(cv, x + 4, y + 6, 74, 5, INK)
    fill_rect(cv, x + 4, y + h - 22, 74, 4, INK)
    # gavel
    draw_line(cv, x + w - 34, y + h - 34, x + w - 12, y + h - 16, BROWN, 4)
    fill_rect(cv, x + w - 40, y + h - 40, 16, 8, BROWN)
    # sound block
    fill_rect(cv, x + w - 30, y + h - 12, 18, 4, INK)
    # scales: beam + two pans
    draw_line(cv, x + w - 52, y + 12, x + w - 52, y + 30, INK, 2)
    draw_line(cv, x + w - 62, y + 14, x + w - 42, y + 14, INK, 2)
    fill_tri(cv, x + w - 68, y + 16, x + w - 56, y + 16, x + w - 62, y + 26, GOLD)
    fill_tri(cv, x + w - 48, y + 16, x + w - 36, y + 16, x + w - 42, y + 26, GOLD)


def scene_tents(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (150, 158, 170))
    # rain lines
    for rx in range(4, w, 12):
        draw_line(cv, x + rx, y + 4, x + rx - 4, y + 16, (90, 130, 190), 1)
    # tents row
    for tx in (4, 34, 64):
        fill_tri(cv, x + tx, y + h - 8, x + tx + 13, y + h - 34, x + tx + 26, y + h - 8, (240, 238, 230))
        fill_tri(cv, x + tx + 10, y + h - 8, x + tx + 13, y + h - 34, x + tx + 16, y + h - 8, INK)
    # puddle
    fill_rect(cv, x + 6, y + h - 6, w - 12, 4, (70, 120, 175))
    # wind swirl
    draw_line(cv, x + w - 30, y + 8, x + w - 16, y + 8, WHITE, 2)
    draw_line(cv, x + w - 26, y + 12, x + w - 12, y + 12, WHITE, 2)


def scene_nepal(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, SKY)
    fill_circle(cv, x + w - 14, y + 10, 6, GOLD)
    # mountains
    fill_tri(cv, x, y + h, x + 26, y + 8, x + 52, y + h, (110, 116, 128))
    fill_tri(cv, x + 34, y + h, x + 62, y + 2, x + 92, y + h, (90, 96, 110))
    # snow caps
    fill_tri(cv, x + 20, y + 16, x + 26, y + 8, x + 32, y + 16, WHITE)
    fill_tri(cv, x + 56, y + 10, x + 62, y + 2, x + 68, y + 10, WHITE)
    # river
    fill_rect(cv, x, y + h - 10, w, 10, SEA)
    draw_line(cv, x + 6, y + h - 7, x + w - 6, y + h - 4, WHITE, 1)
    # cracked glacier chunk
    fill_rect(cv, x + w - 30, y + h - 26, 18, 12, (210, 225, 235))
    draw_line(cv, x + w - 24, y + h - 26, x + w - 20, y + h - 14, INK, 1)


def scene_brent(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (238, 232, 214))
    # rising chart
    draw_line(cv, x + 6, y + h - 16, x + 26, y + h - 26, GREEN, 2)
    draw_line(cv, x + 26, y + h - 26, x + 46, y + h - 20, GREEN, 2)
    draw_line(cv, x + 46, y + h - 20, x + 66, y + h - 34, GREEN, 2)
    draw_line(cv, x + 66, y + h - 34, x + w - 8, y + h - 44, GREEN, 2)
    fill_tri(cv, x + w - 14, y + h - 50, x + w - 4, y + h - 50, x + w - 9, y + h - 40, GREEN)
    # barrel
    fill_rect(cv, x + w - 34, y + h - 30, 22, 26, (30, 30, 36))
    fill_rect(cv, x + w - 34, y + h - 24, 22, 2, GREY)
    fill_rect(cv, x + w - 34, y + h - 12, 22, 2, GREY)
    draw_text(cv, x + w - 30, y + h - 28, "$", 1, GOLD)
    # grid lines
    for gy in (y + 12, y + 24, y + 36):
        hline(cv, x + 4, x + w - 4, gy, LIGHT, 1)


def scene_riyadh(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (16, 18, 34))
    # stars
    for sx, sy in ((10, 8), (30, 14), (w - 10, 8)):
        fill_rect(cv, x + sx, y + sy, 2, 2, WHITE)
    # tower with lit windows
    fill_rect(cv, x + w // 2 - 12, y + 8, 24, h - 12, (90, 140, 190))
    fill_rect(cv, x + w // 2 - 12, y + 8, 24, 4, (120, 175, 220))
    for wy in range(y + 16, y + h - 12, 8):
        fill_rect(cv, x + w // 2 - 8, wy, 5, 4, GOLD)
        fill_rect(cv, x + w // 2 + 3, wy + 4, 5, 4, GOLD)
    # boom star + debris dots
    fill_circle(cv, x + w - 16, y + 14, 4, ORANGE)
    for dx, dy in ((-24, 20), (-18, 26), (-30, 28)):
        fill_rect(cv, x + w + dx, y + dy, 2, 2, WHITE)
    # ground
    hline(cv, x, x + w, y + h - 2, (70, 72, 84), 2)


def scene_haiti(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (222, 214, 190))
    # street
    fill_rect(cv, x, y + h - 16, w, 16, (90, 88, 84))
    hline(cv, x, x + w, y + h - 16, WHITE, 1)
    # flag: blue over red
    fill_rect(cv, x + 6, y + 8, 20, 6, (0, 40, 140))
    fill_rect(cv, x + 6, y + 14, 20, 6, (200, 30, 40))
    draw_line(cv, x + 6, y + 8, x + 6, y + h - 16, INK, 1)
    # soldiers: helmet + body
    for sx in (40, 62, 84):
        fill_circle(cv, x + sx, y + h - 34, 6, (40, 90, 50))
        fill_rect(cv, x + sx - 5, y + h - 28, 10, 14, (60, 110, 60))
        fill_rect(cv, x + sx - 5, y + h - 14, 4, 12, INK)
        fill_rect(cv, x + sx + 1, y + h - 14, 4, 12, INK)
    # houses behind
    fill_rect(cv, x + w - 22, y + h - 40, 18, 24, (190, 150, 110))


def scene_quake(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (210, 226, 232))
    # sea
    fill_rect(cv, x, y + h - 18, w, 18, SEA)
    for wx in range(0, w, 16):
        draw_line(cv, x + wx, y + h - 14, x + wx + 8, y + h - 10, WHITE, 2)
    # seismograph paper + zigzag
    fill_rect(cv, x + 6, y + 8, w - 12, 22, WHITE)
    rect_border(cv, x + 6, y + 8, w - 12, 22, INK, 1)
    pts = [(x + 10, y + 19), (x + 20, y + 19), (x + 26, y + 12), (x + 32, y + 26),
           (x + 38, y + 14), (x + 44, y + 24), (x + 50, y + 19), (x + 60, y + 19),
           (x + 66, y + 10), (x + 72, y + 28), (x + 78, y + 19), (x + w - 10, y + 19)]
    for a, b in zip(pts, pts[1:]):
        draw_line(cv, a[0], a[1], b[0], b[1], RED, 2)
    # shaking house
    fill_rect(cv, x + 12, y + h - 40, 20, 18, (200, 170, 120))
    fill_tri(cv, x + 10, y + h - 40, x + 22, y + h - 50, x + 34, y + h - 40, BROWN)
    fill_rect(cv, x + 18, y + h - 32, 8, 10, INK)


def scene_la(cv, x, y, w, h):
    fill_rect(cv, x, y, w, h, (196, 206, 214))
    # cloud
    fill_circle(cv, x + 20, y + 12, 9, (120, 126, 134))
    fill_circle(cv, x + 32, y + 10, 11, (140, 146, 154))
    fill_circle(cv, x + 44, y + 12, 9, (120, 126, 134))
    # rain
    for rx in range(8, w - 8, 12):
        draw_line(cv, x + rx, y + 22, x + rx - 3, y + 32, (70, 110, 170), 1)
    # hills
    fill_tri(cv, x, y + h, x + 30, y + h - 26, x + 60, y + h, (150, 120, 80))
    fill_tri(cv, x + 44, y + h, x + 74, y + h - 30, x + w, y + h, (130, 100, 66))
    # house + road
    fill_rect(cv, x + w - 34, y + h - 26, 20, 16, WHITE)
    fill_tri(cv, x + w - 36, y + h - 26, x + w - 24, y + h - 34, x + w - 12, y + h - 26, RED)
    fill_rect(cv, x, y + h - 8, w, 8, (70, 70, 74))
    hline(cv, x + 8, x + w - 8, y + h - 4, GOLD, 1)


SCENES = {
    1: scene_kyiv,
    2: scene_boat,
    3: scene_train,
    4: scene_climate,
    5: scene_clipper,
    6: scene_court,
    7: scene_tents,
    8: scene_nepal,
    9: scene_brent,
    10: scene_riyadh,
    11: scene_haiti,
    12: scene_quake,
    13: scene_la,
}


def scene_kyiv_big(cv, x, y, w, h):
    """Lead-size Kyiv: tall skyline, big blast, searchlights, flag."""
    fill_rect(cv, x, y, w, h, (44, 52, 78))
    # moon
    fill_circle(cv, x + 30, y + 22, 10, (235, 232, 210))
    # searchlight beams
    draw_line(cv, x + 60, y + h - 10, x + 150, y + 14, (120, 130, 160), 2)
    draw_line(cv, x + 120, y + h - 10, x + 220, y + 20, (120, 130, 160), 2)
    # skyline, five blocks
    blocks = [(6, 78, 52), (64, 108, 44), (114, 66, 58), (178, 96, 46),
              (230, 72, 50), (286, 88, 40)]
    for bx, bh, bw in blocks:
        fill_rect(cv, x + bx, y + h - bh - 18, bw, bh + 18, (20, 22, 34))
        for wy in range(y + h - bh - 10, y + h - 24, 12):
            for wx in range(x + bx + 6, x + bx + bw - 6, 12):
                fill_rect(cv, wx, wy, 3, 4, GOLD)
    # blast burst + smoke, upper right
    fill_circle(cv, x + w - 58, y + 34, 18, ORANGE)
    fill_circle(cv, x + w - 58, y + 34, 10, GOLD)
    fill_circle(cv, x + w - 88, y + 22, 12, (120, 118, 116))
    fill_circle(cv, x + w - 104, y + 16, 8, (150, 148, 142))
    fill_circle(cv, x + w - 40, y + 60, 9, (120, 118, 116))
    # flag of Ukraine, large, lower left
    fill_rect(cv, x + 14, y + h - 40, 34, 9, (0, 90, 180))
    fill_rect(cv, x + 14, y + h - 31, 34, 9, (255, 210, 0))
    # ground line
    hline(cv, x, x + w, y + h - 2, INK, 2)

# ---------------------------------------------------------------- data
# All facts verified on the web on 3 December 2026. Dates that are NOT
# 3 December live only in the NOT strip at the foot of the page.

LEAD = {
    "kicker": "LEAD STORY - UKRAINE",
    "head1": "KYIV UNDER FIRE",
    "body": "DRONES AND MISSILES POUNDED KYIV ALL DAY. 10 DEAD IN THE "
            "CAPITAL, 6 AT A BUS STATION IN KHARKIV. THE GERMAN EMBASSY'S "
            "WINDOWS WERE BLOWN OUT AND THE NATIONAL OPERA WAS DAMAGED. "
            "MORE THAN 90 HURT ACROSS UKRAINE.",
    "source": "SOURCE: AFP - UKRAINE INTERIOR MINISTRY - MAYOR KLITSCHKO",
}

LEAD2 = ("24 KILLED AS STRIKES", "HIT GERMAN EMBASSY")
LEAD2_ALT = ("24 DEAD, EMBASSY HIT", "IN A DAY OF STRIKES")

# num, short title, sub-line, badge, source, place, lon, lat
SCENE_STORIES = [
    (1, "KYIV UNDER FIRE", "24 KILLED, EMBASSY HIT", "CONFIRMED",
     "AFP", "KYIV, UKRAINE", 30.5, 50.5),
    (2, "BOAT CAPSIZES", "224 DEAD, 171 SAVED", "REPORTED",
     "BBC", "OFF MAURITANIA", -17.0, 21.0),
    (3, "KIM ENDS CHINA VISIT", "TRAIN HOME VIA TIANJIN", "OFFICIAL",
     "REUTERS", "BEIJING - TIANJIN", 117.0, 39.0),
    (4, "NOVEMBER OVER 2C", "FIRST MONTH PAST 2C", "OFFICIAL",
     "COPERNICUS", "GLOBAL", 0.0, 0.0),
    (5, "CLIPPER FLIES PAST", "20:14 UTC, 3,200 KM UP", "FORECAST",
     "NASA", "ATLANTIC, W. AFRICA", -25.0, 8.0),
    (6, "EX-FIRST LADY JAILED", "5 MORE YEARS, 9 TOTAL", "OFFICIAL",
     "REUTERS", "SEOUL, S. KOREA", 127.0, 37.0),
    (7, "STORM SWAMPS TENTS", "20,000 TENTS, 1.5M AT RISK", "REPORTED",
     "GAZA MEDIA OFFICE", "GAZA", 34.5, 31.5),
    (8, "NEPAL DECLARES 3,915", "MISSING SINCE AUGUST", "OFFICIAL",
     "REUTERS", "KATHMANDU, NEPAL", 85.0, 28.0),
    (9, "BRENT HOLDS $95.53", "THIRD DAY UP", "OFFICIAL",
     "REUTERS", "STRAIT OF HORMUZ", 56.0, 26.0),
    (10, "DEBRIS HITS RIYADH", "4 HURT AT OFFICE TOWER", "CONFIRMED",
     "SAUDI CIVIL DEFENCE", "RIYADH, SAUDI ARABIA", 46.7, 24.6),
    (11, "TROOPS LAND IN HAITI", "SALVADORANS BACK POLICE", "REPORTED",
     "AP", "PORT-AU-PRINCE, HAITI", -72.3, 18.5),
    (12, "M5.3 SHAKES MACKAY", "LARGEST IN A DECADE", "OFFICIAL",
     "GEOSCIENCE AUSTRALIA", "MACKAY, QUEENSLAND", 149.0, -21.0),
    (13, "L.A. CLEANS UP", "EMERGENCY AFTER STORM", "OFFICIAL",
     "NWS", "LOS ANGELES, USA", -118.2, 34.0),
]

NUMBERS_A = [
    ("24", "KYIV DEAD"),
    ("224", "BOAT DEAD"),
    ("2.05C", "NOVEMBER"),
    ("20:14", "CLIPPER UTC"),
    ("3,915", "NEPAL DEAD"),
    ("$95.53", "BRENT / BARREL"),
]

NUMBERS_B = [
    ("24", "KYIV DEAD"),
    ("20,000", "TENTS SWAMPED"),
    ("2.05C", "NOVEMBER"),
    ("9 YEARS", "KIM KEON HEE"),
    ("3,915", "NEPAL DEAD"),
    ("M5.3", "MACKAY QUAKE"),
]

TIMELINE = [
    ("OVERNIGHT", "01:59 RIYADH"),
    ("MORNING", "KYIV CENTRE HIT"),
    ("MIDDAY", "M5.3 MACKAY"),
    ("AFTERNOON", "SEOUL VERDICT"),
    ("EVENING", "20:14 CLIPPER"),
    ("TONIGHT", "KIM TRAIN HOME"),
]

# num, headline (source appended in code)
ALSO = [
    (14, "KYIV SHOPPING CENTRE HIT THURSDAY MORNING - 4 KILLED, 26 HURT", "REUTERS"),
    (15, "GERMANY SUMMONS RUSSIAN AMBASSADOR OVER EMBASSY STRIKE", "REUTERS"),
    (16, "KYIV OPERA DAMAGED IN STRIKE; ORCHESTRA MEMBER AMONG DEAD", "BBC"),
    (17, "MOSCOW DENIES TARGETING CIVILIANS, BLAMES KYIV AIR DEFENCE", "RUSSIAN FOREIGN MINISTRY"),
    (18, "CLIPPER IS NASA'S LARGEST DEEP-SPACE CRAFT: 6,000 KG", "NASA"),
    (19, "KIM KEON HEE TOOK DIOR BAG, GOLD TURTLE, $100,000 PAINTING", "REUTERS"),
    (20, "VERDICT LANDS 2 YEARS AFTER YOON'S 3 DEC 2024 MARTIAL LAW DECREE", "KOREA JOONGANG DAILY"),
    (21, "GAZA STORM DAMAGES 67 SITES, HITS 4,902 FAMILIES", "GAZA WINTER EMERGENCY COMMITTEE"),
    (22, "NEPAL FOUND 1,464 BODIES; 112 IDENTIFIED BY DNA", "REUTERS"),
    (23, "BRENT: WTI $87.16; GOLD JUMPS AS TENSIONS RISE", "REUTERS"),
    (24, "RIYADH: 2 SAUDIS, 2 EGYPTIANS HURT; BOOM HEARD NEAR 2 AM", "REUTERS"),
    (25, "HAITI ELECTIONS PUSHED BACK TO JULY 2027", "ASAS PRESS"),
    (26, "MACKAY: 768 FELT REPORTS; UP TO 100 AFTERSHOCKS FEARED", "GEOSCIENCE AUSTRALIA"),
    (27, "KIM TOURS TIANJIN PORT, DAIRY, ANCIENT CULTURE STREET", "XINHUA"),
    (28, "INDIA PARLIAMENT VOTES TO EXPAND LEGISLATURES; LOK SABHA TO 850", "REUTERS"),
    (29, "TOKYO PROSECUTORS SEEK DEATH FOR 'LUFFY' RING LEADER", "JAPAN TIMES"),
    (30, "KIM'S FIRST STATE VISIT TO CHINA; XI TALKS AT ZHONGNANHAI", "REUTERS / KCNA"),
    (31, "BOAT LEFT BARGNY 19 NOV, BOUND FOR CANARY ISLANDS", "BBC"),
]

NOT_STRIP = (
    "NOT 3 DECEMBER - LEAVE THESE OUT OF TODAY: BUFFETT DIES AT 96 (1 DEC) - "
    "CAINE DIES AT 93 (1 DEC) - ESTONIA SHUTS RUSSIA BORDER (1 DEC) - "
    "KIM ARRIVES BEIJING (1 DEC) - EPSTEIN BILL PASSES US HOUSE (1 DEC) - "
    "SLOPAGANDA IS OXFORD WORD OF THE YEAR (1 DEC)"
)

REGIONS = ("EUROPE - WEST AFRICA - EAST ASIA - SOUTH ASIA - MIDDLE EAST - "
           "NORTH AMERICA - CARIBBEAN - OCEANIA - SPACE - GLOBAL - MARKETS - ATLANTIC")

SOURCES_LINE = ("SOURCES: AFP, REUTERS, BBC, NASA, COPERNICUS, KCNA, XINHUA, "
                "NDRRMA, GEOSCIENCE AUSTRALIA, SAUDI CIVIL DEFENCE, AP, NWS")

# ---------------------------------------------------------------- world map
LAND = (198, 202, 172)
OCEAN = (188, 214, 234)

CONTINENTS = [
    # North America (lon, lat)
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 66),
     (-75, 62), (-70, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16),
     (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-135, 58), (-155, 58),
     (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-72, -20),
     (-77, -12), (-80, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 58), (8, 57), (12, 55),
     (18, 56), (21, 60), (25, 65), (30, 70), (40, 68), (45, 60), (40, 50),
     (35, 45), (30, 42), (23, 40), (20, 38), (15, 38), (10, 37), (5, 38),
     (0, 36)],
    # Africa
    [(-17, 15), (-15, 27), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (37, 22), (43, 12), (51, 11), (48, 0),
     (40, -10), (35, -18), (32, -26), (26, -33), (18, -35), (14, -25),
     (12, -15), (13, -5), (9, 4), (-8, 5), (-15, 10)],
    # Asia
    [(40, 68), (50, 70), (60, 70), (70, 72), (80, 73), (100, 76),
     (120, 73), (140, 72), (160, 70), (170, 66), (178, 65), (170, 60),
     (162, 55), (158, 50), (142, 45), (140, 40), (135, 35), (130, 33),
     (127, 38), (122, 40), (120, 32), (115, 23), (108, 18), (105, 10),
     (100, 8), (97, 15), (92, 21), (88, 22), (85, 19), (80, 15),
     (77, 8), (75, 20), (70, 23), (66, 25), (60, 25), (57, 27),
     (52, 28), (48, 30), (44, 29), (40, 32), (38, 36), (36, 36),
     (35, 42), (40, 45), (42, 52), (45, 60), (42, 68)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)],
    # Greenland
    [(-45, 60), (-40, 65), (-30, 68), (-22, 70), (-25, 76), (-35, 80),
     (-50, 78), (-58, 70), (-55, 64), (-50, 60)],
]


def lonlat_to_xy(mx, my, mw, mh, lon, lat):
    px = mx + int((lon + 180.0) / 360.0 * mw)
    py = my + int((75.0 - lat) / 130.0 * mh)
    return px, py


def draw_map(cv, mx, my, mw, mh):
    fill_rect(cv, mx, my, mw, mh, OCEAN)
    rect_border(cv, mx, my, mw, mh, INK, 1)
    for cont in CONTINENTS:
        pts = [lonlat_to_xy(mx, my, mw, mh, lon, lat) for lon, lat in cont]
        fill_poly(cv, pts, LAND)
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = lonlat_to_xy(mx, my, mw, mh, lon, 0)
        vline(cv, gx, my, my + mh, (255, 255, 255), 1)
    for lat in (30, 0, -30):
        _, gy = lonlat_to_xy(mx, my, mw, mh, 0, lat)
        hline(cv, mx, mx + mw, gy, (255, 255, 255), 1)
    # pins 1-13
    for (num, _t, _s, _b, _src, _pl, lon, lat) in SCENE_STORIES:
        px, py = lonlat_to_xy(mx, my, mw, mh, lon, lat)
        fill_circle(cv, px, py, 8, RED)
        rect_border(cv, px - 8, py - 8, 17, 17, WHITE, 1)
        num_s = str(num)
        draw_text(cv, px - text_w(num_s, 1) // 2, py - 3, num_s, 1, WHITE)

# ---------------------------------------------------------------- layout
M = 14
CW = W - 2 * M  # 996


def draw_masthead(cv):
    fill_rect(cv, 0, 0, W, 64, NAVY)
    draw_text(cv, M, 8, "THE WORLD IN ONE DAY", 2, GOLD)
    draw_text(cv, M, 26, "THURSDAY 3 DECEMBER 2026", 4, WHITE)
    draw_text(cv, W - M - text_w("31 STORIES", 2), 8, "31 STORIES", 2, WHITE)
    draw_text(cv, W - M - text_w("12 REGIONS", 2), 26, "12 REGIONS", 2, WHITE)
    draw_text(cv, W - M - text_w("13 SCENES", 2), 44, "13 SCENES", 2, GOLD)
    hline(cv, 0, W, 64, GOLD, 2)


def draw_dateline(cv):
    s = "KYIV: 24 KILLED  |  KIM ENDS CHINA VISIT  |  NOVEMBER OVER 2C"
    draw_text_center(cv, W // 2, 71, s, 2, INK)
    hline(cv, M, W - M, 86, LINE, 1)


def draw_timeline(cv):
    parts = []
    for name, val in TIMELINE:
        parts.append(name + " " + val)
    s = "  >  ".join(parts)
    draw_text(cv, M, 93, "THE DAY:", 1, RED)
    draw_text(cv, M + text_w("THE DAY: ", 1), 93, s, 1, INK)
    hline(cv, M, W - M, 104, LINE, 1)


def draw_lead(cv, variant):
    y0 = 104
    # left column
    draw_text(cv, M, y0 + 8, LEAD["kicker"], 1, RED)
    bw = badge(cv, M + text_w(LEAD["kicker"] + "  ", 1), y0 + 6, "CONFIRMED", 1)
    draw_text(cv, M, y0 + 26, LEAD["head1"], 4, INK)
    h1, h2 = variant["lead2"]
    draw_text(cv, M, y0 + 58, h1, 3, RED)
    draw_text(cv, M, y0 + 84, h2, 3, RED)
    draw_para(cv, M, y0 + 112, LEAD["body"], 1, INK, 82, 4)
    draw_text(cv, M, y0 + 148, LEAD["source"], 1, GREY)
    # right column: scene 1 art
    sx, sy, sw, sh = 630, y0, W - M - 630, 164
    scene_kyiv_big(cv, sx, sy, sw, sh)
    rect_border(cv, sx, sy, sw, sh, INK, 2)
    fill_circle(cv, sx + 14, sy + 14, 11, RED)
    draw_text(cv, sx + 11, sy + 10, "1", 2, WHITE)
    fill_rect(cv, sx, sy + sh - 18, sw, 18, PAPER)
    draw_text(cv, sx + 6, sy + sh - 13, "1. KYIV UNDER FIRE - GERMAN EMBASSY HIT", 1, INK)
    hline(cv, M, W - M, y0 + 164, INK, 2)


def draw_numbers(cv, variant):
    y0 = 268
    fill_rect(cv, 0, y0, W, 44, INK)
    cell = CW // 6
    for i, (num, lab) in enumerate(variant["numbers"]):
        cx = M + i * cell + cell // 2
        draw_text_center(cv, cx, y0 + 6, num, 3, GOLD)
        draw_text_center(cv, cx, y0 + 28, lab, 1, WHITE)
        if i > 0:
            vline(cv, M + i * cell, y0 + 6, y0 + 38, (90, 90, 100), 1)


def draw_scenes(cv, variant):
    y0 = 312
    cell_w = (CW - 3 * 8) // 4
    cell_h = 82
    order = variant["grid"]
    by_num = {row[0]: row for row in SCENE_STORIES}
    for idx, num in enumerate(order):
        row = idx // 4
        col = idx % 4
        cx = M + col * (cell_w + 8)
        cy = y0 + row * (cell_h + 8)
        _n, title, sub, bdg, _src, _pl, _lo, _la = by_num[num]
        SCENES[num](cv, cx, cy, cell_w, 50)
        rect_border(cv, cx, cy, cell_w, 50, INK, 1)
        fill_circle(cv, cx + 10, cy + 10, 8, RED)
        draw_text(cv, cx + 10 - text_w(str(num), 1) // 2, cy + 7, str(num), 1, WHITE)
        draw_text(cv, cx, cy + 54, str(num) + ". " + title, 1, INK)
        draw_text(cv, cx, cy + 64, sub, 1, GREY)
        badge(cv, cx + cell_w - text_w(bdg, 1) - 10, cy + 64, bdg, 1)
        if len(title) + 4 > 34 or len(sub) > 30:
            OVERFLOW[0] += 1


def draw_map_band(cv, variant):
    y0 = 576
    hline(cv, M, W - M, y0, INK, 2)
    my = y0 + 18
    mh = 142
    if variant["map_side"] == 0:
        mx, lx = M, 648
    else:
        mx, lx = 384, M
    draw_text(cv, mx, y0 + 6, "WHERE IT HAPPENED - 13 SCENES ON THE MAP", 1, RED)
    draw_map(cv, mx, my, 626, mh)
    draw_text(cv, lx, y0 + 6, "THE 13 SCENES", 1, RED)
    for i, (num, title, _s, _b, _src, place, _lo, _la) in enumerate(SCENE_STORIES):
        yy = y0 + 20 + i * 11
        draw_text(cv, lx, yy, str(num) + ". " + place, 1, INK)
    hline(cv, M, W - M, y0 + 160, INK, 2)


def draw_also(cv, variant):
    y0 = 736
    draw_text(cv, M, y0 + 4, "ALSO ON THURSDAY 3 DECEMBER", 2, INK)
    draw_text(cv, W - M - text_w("14 - 31", 2), y0 + 4, "14 - 31", 2, RED)
    hline(cv, M, W - M, y0 + 22, LINE, 1)
    col_w = (CW - 16) // 2
    left_items = ALSO[:9]
    right_items = ALSO[9:]
    if variant["also_swap"]:
        left_items, right_items = right_items, left_items
    for col, items in enumerate((left_items, right_items)):
        cx = M + col * (col_w + 16)
        for j, (num, head, src) in enumerate(items):
            yy = y0 + 28 + j * 21
            full = str(num) + ". " + head + " (" + src + ")"
            lines = wrap(full, col_w // 7)
            if len(lines) > 2:
                OVERFLOW[0] += 1
            for k, ln in enumerate(lines[:2]):
                draw_text(cv, cx, yy + k * 9, ln, 1, INK)


def draw_not_strip(cv):
    y0 = 944
    fill_rect(cv, 0, y0, W, 28, (242, 226, 214))
    rect_border(cv, 0, y0, W, 28, RED, 1)
    lines = wrap(NOT_STRIP, 140)
    for i, ln in enumerate(lines[:2]):
        draw_text(cv, M, y0 + 5 + i * 10, ln, 1, RED)


def draw_footer(cv):
    y0 = 976
    x = M
    for name in ("CONFIRMED", "REPORTED", "OFFICIAL", "CLAIM", "FORECAST"):
        w = badge(cv, x, y0, name, 1)
        x += w + 10
    draw_text(cv, x, y0 + 2, "BADGE KEY: GREEN = 2+ WIRES AGREE - YELLOW = ONE SOURCE - BLUE = AGENCY - RED = ONE SIDE - PURPLE = TONIGHT", 1, GREY)
    draw_text(cv, M, y0 + 18, "12 REGIONS: " + REGIONS, 1, INK)
    draw_text(cv, M, y0 + 30, SOURCES_LINE, 1, GREY)
    draw_text(cv, M, y0 + 41, "DRAWN IN CODE - NO PHOTOS - ALL FACTS VERIFIED 3 DEC 2026", 1, INK)


# ---------------------------------------------------------------- variants
# 15 candidates: lead wording x numbers set x grid order x map side x ALSO swap
GRID_A = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
GRID_B = [4, 5, 2, 3, 6, 7, 8, 9, 10, 11, 12, 13]
GRID_C = [2, 3, 6, 7, 4, 5, 8, 9, 10, 11, 12, 13]

VARIANTS = [
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_A, "map_side": 0, "also_swap": False},
    {"lead2": LEAD2_ALT, "numbers": NUMBERS_A, "grid": GRID_A, "map_side": 0, "also_swap": False},
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_B, "map_side": 0, "also_swap": False},
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_A, "map_side": 1, "also_swap": False},
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_A, "map_side": 0, "also_swap": True},
    {"lead2": LEAD2, "numbers": NUMBERS_B, "grid": GRID_A, "map_side": 0, "also_swap": False},
    {"lead2": LEAD2_ALT, "numbers": NUMBERS_A, "grid": GRID_B, "map_side": 0, "also_swap": False},
    {"lead2": LEAD2_ALT, "numbers": NUMBERS_A, "grid": GRID_A, "map_side": 1, "also_swap": False},
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_C, "map_side": 0, "also_swap": False},
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_B, "map_side": 1, "also_swap": False},
    {"lead2": LEAD2_ALT, "numbers": NUMBERS_B, "grid": GRID_C, "map_side": 1, "also_swap": True},
    {"lead2": LEAD2, "numbers": NUMBERS_B, "grid": GRID_B, "map_side": 1, "also_swap": False},
    {"lead2": LEAD2_ALT, "numbers": NUMBERS_A, "grid": GRID_A, "map_side": 0, "also_swap": True},
    {"lead2": LEAD2, "numbers": NUMBERS_B, "grid": GRID_C, "map_side": 0, "also_swap": True},
    {"lead2": LEAD2, "numbers": NUMBERS_A, "grid": GRID_C, "map_side": 1, "also_swap": True},
]

DEFAULT_VARIANT = 0


def render(variant_idx):
    variant = VARIANTS[variant_idx]
    OVERFLOW[0] = 0
    cv = new_canvas()
    draw_masthead(cv)
    draw_dateline(cv)
    draw_timeline(cv)
    draw_lead(cv, variant)
    draw_numbers(cv, variant)
    draw_scenes(cv, variant)
    draw_map_band(cv, variant)
    draw_also(cv, variant)
    draw_not_strip(cv)
    draw_footer(cv)
    return png_bytes(cv)


def main():
    idx = int(os.environ.get("V2_VARIANT", str(DEFAULT_VARIANT)))
    data = render(idx)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("variant=%d bytes=%d overflow=%d sha256=%s" % (
        idx, len(data), OVERFLOW[0],
        __import__("hashlib").sha256(data).hexdigest()))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Front page for 3 December 2026: the world mourns Warren Buffett.

Draws a 1024x1024 newspaper front page with the standard library only.
Lead story: Warren Buffett dies at 96 (Berkshire Hathaway announced it
1 Dec; tributes poured in through 3 Dec). Below the lead, six verified
stories from 3 December itself, across regions and fields. The date the
page sums up is named in the masthead, the dateline and the footer.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default: out/entry.png).
Deterministic: same bytes on every run.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (163, 22, 33)
GRAY = (96, 92, 84)
NAVY = (31, 42, 68)
SKIN = (232, 195, 154)
HAIR = (198, 198, 198)
SKY = (223, 229, 232)
WHITE = (255, 255, 255)
SHIRT = (250, 250, 246)

# 5x7 bitmap font, one row per string, "1" = ink. Written for this page.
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
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        base = (yy * W + x) * 3
        for xx in range(w):
            i = base + xx * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x0, x1, y, c, t=1):
    for t2 in range(t):
        for x in range(x0, x1 + 1):
            px(x, y + t2, c)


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


def fill_circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        for x in range(cx - dx, cx + dx + 1):
            px(x, cy + dy, c)


def fill_triangle(p1, p2, p3, c):
    pts = sorted([p1, p2, p3], key=lambda p: p[1])
    (x1, y1), (x2, y2), (x3, y3) = pts
    if y1 == y3:
        return
    def edge(xa, ya, xb, yb, y):
        if yb == ya:
            return xa
        return xa + (xb - xa) * (y - ya) / (yb - ya)
    for y in range(y1, y3 + 1):
        if y < y2:
            xa = edge(x1, y1, x2, y2, y)
            xb = edge(x1, y1, x3, y3, y)
        else:
            xa = edge(x2, y2, x3, y3, y)
            xb = edge(x1, y1, x3, y3, y)
        lo, hi = int(min(xa, xb)), int(max(xa, xb))
        for x in range(lo, hi + 1):
            px(x, y, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, bold=False):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"] if "?" in FONT else FONT[" "])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    rect(cx + col * scale, y + r * scale, scale, scale, c)
                    if bold:
                        rect(cx + col * scale + 1, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_centered(cx, y, s, scale, c, bold=False):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c, bold)


def wrap(s, max_chars):
    lines, cur = [], ""
    for word in s.split(" "):
        nxt = word if not cur else cur + " " + word
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, scale, max_chars, c, lh, bold=False):
    for i, ln in enumerate(wrap(s, max_chars)):
        draw_text(x, y + i * lh, ln, scale, c, bold)
    return y + len(wrap(s, max_chars)) * lh


def portrait(bx, by, bw, bh):
    # frame + sky
    rect(bx, by, bw, bh, INK)
    rect(bx + 2, by + 2, bw - 4, bh - 4, SKY)
    cx = bx + bw // 2
    # grey hair cap, then face
    fill_circle(cx, by + 100, 62, HAIR)
    fill_circle(cx, by + 112, 56, SKIN)
    # glasses: dark rings, lenses show the face
    for gx in (cx - 23, cx + 23):
        fill_circle(gx, by + 108, 19, INK)
        fill_circle(gx, by + 108, 15, SKIN)
        fill_circle(gx, by + 108, 3, INK)
    line(cx - 4, by + 108, cx + 4, by + 108, INK)
    line(cx - 42, by + 106, cx - 56, by + 102, INK)
    line(cx + 42, by + 106, cx + 56, by + 102, INK)
    # nose + smile (corners up, centre down)
    line(cx, by + 118, cx - 2, by + 132, INK)
    line(cx - 2, by + 132, cx + 3, by + 134, INK)
    for dx in range(-22, 23):
        px(cx + dx, by + 134 + (22 * 22 - dx * dx) // 55, INK)
        px(cx + dx, by + 135 + (22 * 22 - dx * dx) // 55, INK)
    # suit, shirt, tie
    rect(bx + 28, by + 208, bw - 56, 58, NAVY)
    fill_triangle((cx, by + 208), (cx - 26, by + 266), (cx + 26, by + 266), SHIRT)
    fill_triangle((cx, by + 212), (cx - 9, by + 232), (cx + 9, by + 232), RED)
    fill_triangle((cx - 9, by + 232), (cx + 9, by + 232), (cx, by + 264), RED)
    # caption strip
    rect(bx + 2, by + bh - 34, bw - 4, 32, WHITE)
    draw_centered(cx, by + bh - 26, "WARREN BUFFETT 1930-2026", 2, INK)


def main():
    rect(0, 0, W, H, PAPER)

    # masthead
    draw_centered(W // 2, 30, "THE DAILY ORACLE", 9, INK, bold=True)
    draw_centered(W // 2, 104, "THURSDAY, 3 DECEMBER 2026", 3, INK)
    hline(36, W - 37, 132, INK, 3)
    hline(36, W - 37, 138, INK, 1)

    # lead headline
    draw_centered(W // 2, 152, "THE ORACLE OF OMAHA", 8, INK, bold=True)
    x = (W - text_w("DIES AT 96", 13)) // 2
    x = draw_text(x, 218, "DIES AT ", 13, INK, bold=True)
    draw_text(x, 218, "96", 13, RED, bold=True)
    hline(36, W - 37, 326, INK, 2)

    # portrait, left
    portrait(36, 340, 324, 300)

    # lead text, right
    x0 = 384
    draw_text(x0, 344, "OBITUARY", 3, RED, bold=True)
    y = draw_wrapped(
        x0, 372,
        "WARREN BUFFETT, THE ORACLE OF OMAHA, HAS DIED AT 96. "
        "BERKSHIRE HATHAWAY SAID THE INVESTOR PASSED AWAY "
        "PEACEFULLY ON TUESDAY.",
        3, 33, INK, 26)
    y = draw_wrapped(
        x0, y + 14,
        "BORN 30 AUG 1930 - TOOK BERKSHIRE IN 1965",
        2, 50, GRAY, 19)
    y = draw_wrapped(
        x0, y,
        "CEO TO 2025 - HEIR GREG ABEL - $20M TO $1.2T",
        2, 50, GRAY, 19)
    hline(x0, W - 37, y + 12, GRAY, 1)
    draw_wrapped(
        x0, y + 26,
        '"PRICE IS WHAT YOU PAY. VALUE IS WHAT YOU GET." '
        "- WARREN BUFFETT",
        3, 33, INK, 26)

    hline(36, W - 37, 656, INK, 2)

    # also today
    draw_text(36, 668, "ALSO TODAY", 4, INK, bold=True)
    draw_text(W - 37 - text_w("3 DECEMBER 2026", 3), 672, "3 DECEMBER 2026", 3, GRAY)

    items = [
        ("KIM IN BEIJING",
         "Kim Jong Un arrives in Beijing for his first state visit to China in 15 years."),
        ("EPSTEIN FILES BILL",
         "House votes to force release of more Epstein files; bill goes to Trump."),
        ("OIL ABOVE $96",
         "Brent crude passes $96 a barrel as Hormuz shipping fears grow."),
        ("FLASH FLOODS IN L.A.",
         "Los Angeles warns of life-threatening flash floods as a winter storm nears."),
        ("KYIV UNDER FIRE",
         "Russian strikes kill 24 across Ukraine; German embassy in Kyiv damaged."),
        ("WORD OF THE YEAR",
         "Oxford names 'slopaganda' its Word of the Year 2026."),
    ]
    col_x = (36, 524)
    for i, (head, desc) in enumerate(items):
        cx0 = col_x[i % 2]
        cy = 712 + (i // 2) * 81
        rect(cx0, cy + 2, 10, 10, RED)
        draw_text(cx0 + 18, cy, head, 3, INK, bold=True)
        draw_wrapped(cx0 + 18, cy + 26, desc, 2, 36, GRAY, 19)

    hline(36, W - 37, 956, INK, 1)
    draw_centered(W // 2, 968, "THURSDAY 3 DECEMBER 2026 - THE WORLD IN ONE IMAGE", 2, GRAY)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    print("wrote", path, len(png), "bytes")


if __name__ == "__main__":
    main()

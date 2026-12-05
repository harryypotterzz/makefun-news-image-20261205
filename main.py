#!/usr/bin/env python3
"""Saturday, 5 December 2026 - The World's News in One Image.

A self-contained newspaper front page rendered as a 1024x1024 PNG.
Python 3.13 standard library only. No network, no third-party packages,
no external fonts or images. Deterministic: two runs produce byte-identical
output.

Usage:
    python3 main.py
Writes to $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png by default.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn for this entry. Each glyph is 7 rows of 5 bits.
# Only capitals, digits and a few punctuation marks are needed: all copy
# is upper-cased before it is drawn.
# ---------------------------------------------------------------------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    '\u00b0': ("01100", "10010", "01100", "00000", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------------------
# Canvas: flat RGB buffer with small drawing primitives.
# ---------------------------------------------------------------------------
PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (18, 38, 66)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
SKY = (221, 232, 242)
GOLD = (201, 141, 32)
ORANGE = (214, 90, 32)
CREAM = (247, 243, 234)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x0, x1, y, c, t=1):
    for yy in range(y, y + t):
        for x in range(max(0, x0), min(W, x1)):
            px(x, yy, c)


def vline(x, y0, y1, c, t=1):
    for xx in range(x, x + t):
        for y in range(max(0, y0), min(H, y1)):
            px(xx, y, c)


def outline(x0, y0, x1, y1, c, t=2):
    hline(x0, x1, y0, c, t)
    hline(x0, x1, y1 - t, c, t)
    vline(x0, y0, y1, c, t)
    vline(x1 - t, y0, y1, c, t)


def line(x0, y0, x1, y1, c, t=1):
    dx = x1 - x0
    dy = y1 - y0
    n = max(abs(dx), abs(dy), 1)
    for s in range(n + 1):
        x = x0 + dx * s // n
        y = y0 + dy * s // n
        for a in range(t):
            for b in range(t):
                px(x + a, y + b, c)


def disc(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            px(x, y, c)


def ring(cx, cy, r, c, t=3):
    for y in range(cy - r - t, cy + r + t + 1):
        for x in range(cx - r - t, cx + r + t + 1):
            d = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
            if r - t <= d <= r:
                px(x, y, c)


def starburst(cx, cy, r1, r2, points, c):
    for k in range(points * 2):
        ang = math.pi * k / points - math.pi / 2
        r = r1 if k % 2 == 0 else r2
        x = int(cx + r * math.cos(ang))
        y = int(cy + r * math.sin(ang))
        line(cx, cy, x, y, c, 4)


def text(s, x, y, scale, c):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(cx + col * scale, y + row * scale,
                              cx + (col + 1) * scale, y + (row + 1) * scale, c)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(s.upper()) * 6 * scale - scale


def centre(s, y, scale, c, x0=0, x1=W):
    w = text_w(s, scale)
    text(s, x0 + (x1 - x0 - w) // 2, y, scale, c)


def wrap(s, max_chars):
    words = s.upper().split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(s, x, y, max_chars, scale, c, leading=None):
    if leading is None:
        leading = 9 * scale
    for ln in wrap(s, max_chars):
        text(ln, x, y, scale, c)
        y += leading
    return y


# ---------------------------------------------------------------------------
# Layout: a newspaper front page for Saturday 5 December 2026.
#
# Stories (all first reported on 5 December 2026, checked against the
# morning wires):
#  1. LEBANON - grenade blast wounds soldiers amid Hezbollah protests
#  2. MARKETS - Bitcoin falls below $50,000 on encryption-security fears
#  3. USA - ex-Trump adviser John Bolton jailed; Supreme Court lets the
#     Fort Hood execution go ahead
#  4. ASIA - Kim Jong Un ends his state visit to China
#  5. CLIMATE - WMO warns a strong El Nino may last into 2027
#  6. GAZA - winter rains flood displacement camps
# Ticker: India passes women's reservation bill; Gukesh draws Game 9 of
# the world chess championship; Norway ousts its Nobel committee chair;
# fire kills five at Russia's Sarov nuclear centre.
# ---------------------------------------------------------------------------
fill_rect(0, 0, W, H, PAPER)

# Masthead ---------------------------------------------------------------
fill_rect(0, 0, W, 118, NAVY)
centre("THE WORLD IN ONE IMAGE", 14, 2, GOLD)
centre("SATURDAY 5 DECEMBER 2026", 44, 5, WHITE)
hline(0, W, 118, RED, 6)

# Lead story: Lebanon ----------------------------------------------------
fill_rect(24, 140, 1000, 470, SKY)
outline(24, 140, 1000, 470, NAVY, 3)
text("LEBANON  •  TOP STORY", 44, 156, 2, RED)
para("GRENADE BLAST WOUNDS SOLDIERS IN LEBANON", 44, 186, 26, 4, INK)
para("HEZBOLLAH PROTESTS SPREAD AS TROOPS ARE HIT IN THE BLAST",
     44, 186 + 2 * 36 + 8, 44, 2, INK)
para("SOLDIERS WERE WOUNDED WHEN A GRENADE WAS THROWN DURING STREET "
     "PROTESTS. THE PRIME MINISTER CALLED OFF A TRIP TO QATAR AS THE "
     "UNREST GREW.", 44, 330, 56, 2, GREY)
# drawn scene: skyline + burst
for i, bh in enumerate((70, 110, 86, 128, 96)):
    fill_rect(660 + i * 62, 470 - 40 - bh, 660 + i * 62 + 48, 470 - 40, NAVY)
starburst(820, 250, 96, 44, 8, ORANGE)
disc(820, 250, 34, RED)
text("BOOM", 790, 238, 2, WHITE)

# Second row: Bitcoin (left) and USA justice (right) ----------------------
# Bitcoin panel
fill_rect(24, 486, 494, 712, WHITE)
outline(24, 486, 494, 712, NAVY, 3)
text("MARKETS", 44, 502, 2, RED)
_y = para("BITCOIN FALLS BELOW $50,000", 44, 532, 22, 3, INK)
para("ENCRYPTION SECURITY FEARS HIT CRYPTO", 44, _y + 6, 30, 2, GREY)
disc(430, 660, 42, GOLD)
ring(430, 660, 42, (140, 96, 16), 4)
text("B", 416, 640, 3, WHITE)
text("CRYPTO FEAR AT RECORD LOW", 44, 688, 1, GREY)
# USA panel
fill_rect(530, 486, 1000, 712, WHITE)
outline(530, 486, 1000, 712, NAVY, 3)
text("UNITED STATES", 550, 502, 2, RED)
_y = para("BOLTON JAILED; COURT CLEARS FORT HOOD EXECUTION", 550, 532, 24, 3, INK)
para("EX-TRUMP ADVISER HELD OVER CLASSIFIED FILES", 550, _y + 6, 34, 2, GREY)
for _bx in range(884, 960, 16):
    fill_rect(_bx, 630, _bx + 8, 690, INK)
text("DEC 5: EXECUTION SET TO GO AHEAD", 550, 688, 1, GREY)

# Third row: three stories ------------------------------------------------
def story_box(x0, x1, tag, head, sub, accent):
    fill_rect(x0, 728, x1, 930, WHITE)
    outline(x0, 728, x1, 930, NAVY, 3)
    fill_rect(x0, 728, x1, 734, accent)
    text(tag, x0 + 16, 744, 2, RED)
    para(head, x0 + 16, 774, (x1 - x0 - 32) // (6 * 2), 2, INK)
    para(sub, x0 + 16, 774 + 3 * 18 + 6, (x1 - x0 - 32) // (6 * 1) - 2, 1, GREY)


story_box(24, 344, "ASIA", "KIM ENDS STATE VISIT TO CHINA",
          "NORTH KOREA LEADER MEETS XI IN BEIJING", RED)
story_box(360, 680, "CLIMATE", "WMO: EL NINO MAY LAST INTO 2027",
          "STRONG EVENT, HEAT AND FLOOD RISK", ORANGE)
story_box(696, 1000, "GAZA", "RAINS FLOOD GAZA CAMPS",
          "WINTER STORMS HIT DISPLACED FAMILIES", BLUE)

# Footer ticker ----------------------------------------------------------
fill_rect(0, 946, W, 1024, NAVY)
para("ALSO: INDIA PASSES WOMENS RESERVATION BILL  •  GUKESH DRAWS GAME 9 "
     "•  NORWAY OUSTS NOBEL CHAIR  •  FIRE KILLS FIVE AT RUSSIAS SAROV CENTRE",
     24, 968, 150, 1, CREAM)


# ---------------------------------------------------------------------------
# PNG encoder (pure stdlib, deterministic: fixed compression, no metadata).
# ---------------------------------------------------------------------------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()

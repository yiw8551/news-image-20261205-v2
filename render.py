#!/usr/bin/env python3
"""news-image-20261205 v2 renderer — pure stdlib, written from scratch.

Draws a 1024x1024 newspaper front page summing up Saturday 5 December 2026:
40 stories, 11 regions, 6 continents, 13 numbered scene cards + world map.
Writes entry.png next to this file. Deterministic: no time, no randomness.
"""
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 42, 32)
NAVY = (31, 58, 95)
BLUE = (43, 94, 167)
GOLD = (168, 132, 40)
GRAY = (105, 105, 100)
LINE = (198, 188, 168)
WHITE = (255, 255, 255)
SKY = (214, 230, 240)
SEA = (178, 205, 228)
LAND = (222, 208, 172)
FLAME = (214, 96, 32)
GREEN = (46, 110, 62)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 chars; '#' = ink, '.' = empty.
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
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}
# 'p' and 'q' have 8 rows in the table above (descenders); normalise to 7.
FONT['p'] = FONT['p'][:7]
FONT['q'] = FONT['q'][:7]


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                for xx in range(x, x + w):
                    if 0 <= xx < self.w:
                        self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def box(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c, fill=True):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
                if fill:
                    if v <= 1.0:
                        self.set(xx, yy, c)
                else:
                    if abs(v - 1.0) <= 0.12:
                        self.set(xx, yy, c)

    def semi_ellipse_top(self, cx, cy, rx, ry, c):
        """Filled upper half of an ellipse (rows cy-ry .. cy)."""
        for yy in range(cy - ry, cy + 1):
            v = 1.0 - ((yy - cy) / ry) ** 2
            if v < 0:
                continue
            hw = int(rx * (v ** 0.5))
            for xx in range(cx - hw, cx + hw + 1):
                self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or yy == ymax:
                    t = (yy - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.set(xx, yy, c)

    def text(self, x, y, s, scale=1, color=INK):
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for r, row in enumerate(g):
                for cc, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + cc * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale


def wrap(s, width_chars):
    """Greedy word wrap to a list of lines, each <= width_chars."""
    lines, cur = [], ""
    for word in s.split(" "):
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= width_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(cv, x, y, s, width_chars, scale=1, color=INK, leading=None):
    """Wrapped text block; returns y just below the last line."""
    lh = (leading if leading is not None else 9 * scale)
    for ln in wrap(s, width_chars):
        cv.text(x, y, ln, scale, color)
        y += lh
    return y


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- scenes
# Each pictogram draws inside a box (x, y, w, h). Keep them simple and bold.

def scene_jet(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 16, w, 16, SEA)
    cv.line(x + 6, y + h - 8, x + w - 6, y + h - 8, BLUE)
    # jet: nose right
    cv.triangle([(x + 8, y + h // 2 - 4), (x + 8, y + h // 2 + 8),
                 (x + w - 10, y + h // 2 + 2)], NAVY)
    cv.triangle([(x + w // 2 - 6, y + h // 2 - 2), (x + w // 2 + 8, y + h // 2 - 2),
                 (x + w // 2 + 2, y + h // 2 - 16)], NAVY)
    cv.triangle([(x + w // 2 - 4, y + h // 2 + 4), (x + w // 2 + 10, y + h // 2 + 4),
                 (x + w // 2 + 2, y + h // 2 + 16)], NAVY)
    cv.circle(x + w - 16, y + h - 22, 7, RED)
    cv.text(x + w - 19, y + h - 25, "?", 1, WHITE)


def scene_fire(cv, x, y, w, h):
    cv.rect(x, y, w, h, (38, 38, 38))
    cv.triangle([(x + w // 2, y + 6), (x + 8, y + h - 8), (x + w - 8, y + h - 8)],
                FLAME)
    cv.triangle([(x + w // 2, y + 22), (x + w // 2 - 16, y + h - 8),
                 (x + w // 2 + 16, y + h - 8)], GOLD)
    cv.rect(x, y + h - 10, w, 10, (20, 20, 20))


def scene_tunnel(cv, x, y, w, h):
    cv.rect(x, y, w, h, (52, 52, 52))
    # tunnel mouth: arch opening into darkness
    cv.semi_ellipse_top(x + w // 2, y + h, w // 2 - 4, h - 8, (12, 12, 12))
    # flame inside the mouth
    cv.triangle([(x + w // 2, y + h - 34), (x + w // 2 - 12, y + h - 4),
                 (x + w // 2 + 12, y + h - 4)], FLAME)
    cv.triangle([(x + w // 2, y + h - 22), (x + w // 2 - 6, y + h - 4),
                 (x + w // 2 + 6, y + h - 4)], GOLD)
    cv.rect(x + 6, y + h - 12, 16, 7, GOLD)
    cv.rect(x + w - 22, y + h - 12, 16, 7, GOLD)


def scene_court(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.triangle([(x + 4, y + 26), (x + w // 2, y + 6), (x + w - 4, y + 26)], NAVY)
    for i in range(4):
        cx = x + 10 + i * (w - 20) // 3
        cv.rect(cx, y + 28, 5, h - 34, WHITE)
    cv.rect(x, y + h - 8, w, 8, NAVY)
    cv.vline(x + w - 10, y + 4, 22, INK, 2)
    cv.rect(x + w - 10, y + 4, 14, 9, RED)


def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 214, 178))
    cv.triangle([(x + 4, y + h - 6), (x + w // 2, y + 10), (x + w - 4, y + h - 6)],
                (120, 96, 66))
    cv.rect(x + w // 2 - 12, y + h - 22, 24, 16, (60, 48, 36))
    cv.line(x + 8, y + 10, x + w - 8, y + 26, INK)
    cv.line(x + 8, y + 26, x + w - 8, y + 10, INK)
    cv.circle(x + w // 2, y + 16, 6, GOLD)


def scene_atom(cv, x, y, w, h):
    cv.rect(x, y, w, h, (38, 38, 38))
    cv.ellipse(x + w // 2, y + h // 2, w // 2 - 8, h // 4 - 4, RED, fill=False)
    cv.ellipse(x + w // 2, y + h // 2, w // 4 - 2, h // 2 - 8, GOLD, fill=False)
    cv.circle(x + w // 2, y + h // 2, 6, WHITE)
    cv.circle(x + w - 12, y + 12, 3, GOLD)
    cv.circle(x + 12, y + h - 12, 3, GOLD)


def scene_wave_house(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 22, w, 22, SEA)
    cv.line(x + 4, y + h - 14, x + w - 4, y + h - 14, BLUE)
    cv.rect(x + w // 2 - 16, y + 12, 32, 24, (196, 160, 110))
    cv.triangle([(x + w // 2 - 20, y + 14), (x + w // 2, y + 2),
                 (x + w // 2 + 20, y + 14)], RED)
    cv.rect(x + w // 2 - 5, y + 24, 10, 12, INK)


def scene_bitcoin(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 24, 24))
    cv.circle(x + w // 2 - 4, y + h // 2 - 6, 20, GOLD)
    cv.text(x + w // 2 - 10, y + h // 2 - 13, "B", 2, (24, 24, 24))
    cv.line(x + w - 14, y + 8, x + w - 14, y + h - 8, RED)
    cv.triangle([(x + w - 20, y + h - 16), (x + w - 8, y + h - 16),
                 (x + w - 14, y + h - 4)], RED)


def scene_chip(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 24, 24))
    cv.rect(x + w // 2 - 16, y + h // 2 - 16, 32, 32, NAVY)
    cv.box(x + w // 2 - 16, y + h // 2 - 16, 32, 32, GOLD, 2)
    for i in range(4):
        xx = x + w // 2 - 12 + i * 8
        cv.vline(xx, y + h // 2 - 24, 8, GOLD, 2)
        cv.vline(xx, y + h // 2 + 16, 8, GOLD, 2)
    cv.text(x + w // 2 - 5, y + h // 2 - 6, "?", 2, WHITE)


def scene_asteroid(cv, x, y, w, h):
    cv.rect(x, y, w, h, (16, 16, 28))
    for sx, sy in ((10, 10), (w - 12, 14), (w // 2, 8), (14, h - 12)):
        cv.set(x + sx, y + sy, WHITE)
        cv.set(x + sx + 1, y + sy, WHITE)
    cv.circle(x + w // 2, y + h // 2 + 4, 16, (150, 148, 140))
    cv.circle(x + w // 2 - 5, y + h // 2, 4, (110, 108, 100))
    cv.rect(x + w - 22, y + 8, 12, 8, GOLD)
    cv.line(x + w - 16, y + 16, x + w // 2 + 10, y + h // 2 - 6, GOLD)


def scene_drum(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 226, 196))
    cv.ellipse(x + w // 2, y + 18, 22, 8, RED)
    cv.rect(x + w // 2 - 22, y + 18, 44, h - 30, NAVY)
    cv.ellipse(x + w // 2, y + h - 12, 22, 8, (20, 40, 80))
    cv.circle(x + w // 2, y + 8, 6, GOLD)
    cv.circle(x + w - 14, y + h - 16, 5, GREEN)


def scene_bars(cv, x, y, w, h):
    cv.rect(x, y, w, h, (210, 210, 205))
    for i in range(5):
        xx = x + 8 + i * (w - 16) // 4
        cv.vline(xx, y + 4, h - 8, INK, 3)
    cv.rect(x, y + 6, w, 5, INK)
    cv.rect(x, y + h - 11, w, 5, INK)


def scene_boat(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 14, y + 12, 8, GOLD)
    cv.rect(x, y + h - 18, w, 18, SEA)
    cv.line(x + 4, y + h - 10, x + w - 4, y + h - 10, BLUE)
    cv.triangle([(x + 10, y + h - 18), (x + w - 10, y + h - 18),
                 (x + w - 16, y + h - 34)], (120, 80, 50))
    cv.vline(x + w // 2, y + h - 44, 12, INK, 2)
    cv.rect(x + w // 2, y + h - 44, 12, 8, RED)


SCENES = {1: scene_jet, 2: scene_tunnel, 3: scene_court, 4: scene_mine,
          5: scene_atom, 6: scene_fire, 7: scene_bitcoin, 8: scene_chip,
          9: scene_asteroid, 10: scene_wave_house, 11: scene_drum,
          12: scene_bars, 13: scene_boat}


def big_card(cv, x, y, w, h, num, title, why, src):
    cv.rect(x, y, w, h, WHITE)
    cv.box(x, y, w, h, NAVY, 2)
    pic_h = 74
    SCENES[num](cv, x + 2, y + 2, w - 4, pic_h)
    cv.circle(x + 16, y + pic_h + 14, 11, RED)
    cv.text(x + 12, y + pic_h + 7, str(num), 1, WHITE)
    ty = y + pic_h + 4
    text_block(cv, x + 32, ty, title, (w - 40) // 12, scale=2,
               color=INK, leading=16)
    wy = ty + 34
    cv.text(x + 8, wy, "WHY IT MATTERS", 1, RED)
    text_block(cv, x + 8, wy + 10, why, (w - 16) // 6, scale=1,
               color=INK, leading=9)
    cv.text(x + 8, y + h - 12, src, 1, GRAY)


def small_card(cv, x, y, w, h, num, title, src):
    cv.rect(x, y, w, h, WHITE)
    cv.box(x, y, w, h, LINE, 1)
    SCENES[num](cv, x + 1, y + 1, 46, h - 2)
    cv.circle(x + 56, y + 12, 9, RED)
    cv.text(x + 53, y + 6, str(num), 1, WHITE)
    text_block(cv, x + 68, y + 5, title, (w - 74) // 6, scale=1,
               color=INK, leading=9)
    cv.text(x + 68, y + h - 11, src, 1, GRAY)

# ---------------------------------------------------------------- page data
HEADLINE = ["A FIRING SQUAD AT FORT HOOD,",
            "A JET DOWN IN THE GULF, AND",
            "BITCOIN'S $42,000 CRASH"]
LEDE = ("America executes a soldier by firing squad for the first time "
        "since 1945, a US jet goes down off Iran amid friendly-fire claims, "
        "and Bitcoin crashes below $42,000 - while a tunnel fire kills 26 "
        "in China and hostages die in Pakistan.")

TIMELINE = [
    ("00-04 UTC", ["F-16 down", "Tianwen-2 samples"]),
    ("04-08 UTC", ["Papua toll 62", "Fujian toll reported"]),
    ("08-12 UTC", ["Gambia polls open", "MI6 briefing"]),
    ("12-16 UTC", ["Reko Diq siege ends", "Bolton sentenced"]),
    ("16-20 UTC", ["Fort Hood execution", "Bitcoin below $42,000"]),
    ("20-24 UTC", ["Waltz named", "Markets close down"]),
]

NUMBERS = [
    ("62", "PAPUA UNREST DEAD"),
    ("26", "FUJIAN TUNNEL DEAD"),
    ("8", "REKO DIQ HOSTAGES DEAD"),
    ("5", "SAROV CENTRE DEAD"),
    ("23", "MIGRANTS DIE OFF TUNISIA"),
    ("$42,000", "BITCOIN CYCLE LOW"),
]

BIG = [
    (1, "JET DOWN IN THE GULF",
     "Iran claims friendly fire; the pilot was rescued by a drone boat off "
     "Oman. The US-Iran war is nine months old.",
     "Reuters / AP"),
    (2, "TUNNEL FIRE KILLS 26",
     "A truck fire in a Fujian highway tunnel, reported 5 Dec; most died "
     "of smoke. One of China's deadliest road accidents this year.",
     "BBC / state media"),
    (3, "FIRING SQUAD AT FORT HOOD",
     "Nidal Hasan, who killed 13 in 2009, is executed - the first US "
     "military execution since 1961, first firing squad since 1945.",
     "AP / Reuters"),
]

SMALL = [
    (4, "SIEGE ENDS: 8 HOSTAGES DEAD", "Reuters / BBC"),
    (5, "FIRE AT NUCLEAR CENTRE: 5 DEAD", "BBC / Reuters"),
    (6, "PAPUA TOLL REACHES 62", "BBC / Reuters"),
    (7, "BITCOIN BELOW $42,000", "One Turn"),
    (8, "HUANG: 'I DON'T RECALL' x250", "Horizon"),
    (9, "CHINA SAMPLES AN ASTEROID", "CNSA / SpaceNews"),
    (10, "GAZA FLOODS KILL A BOY, 5", "Reuters"),
    (11, "GAMBIA VOTES WITH MARBLES", "Reuters"),
    (12, "BOLTON JAILED 6 MONTHS", "BBC"),
    (13, "23 MIGRANTS DIE OFF TUNISIA", "Reuters"),
]

PINS = [(1, 700, 622), (2, 830, 622), (3, 150, 628), (4, 742, 612),
        (5, 605, 592), (6, 905, 662), (7, 238, 612), (8, 108, 632),
        (9, 858, 598), (10, 578, 622), (11, 468, 648), (12, 208, 638),
        (13, 522, 628)]

BRIEFS = [
    (14, "US destroys a second Iranian mine-laying boat in Hormuz.", "Reuters"),
    (15, "Iran's president: Tehran is ready for dialogue with the US.", ""),
    (16, "Qatar's emir and Trump discuss maritime security and Gaza.", "Reuters"),
    (17, "Vance meets Qatari and Emirati officials on Iran outreach.", ""),
    (18, "US to send 500 international troops for a Gaza deployment.", ""),
    (19, "Six Israeli MPs split from Bennett to back Eisenkot.", "Reuters"),
    (20, "Palestinian dies of medical neglect in Israeli detention.", ""),
    (21, "Trump pardons jazz legend Billie Holiday, 80 years on.", "BBC"),
    (22, "Trump renames a California forest for John Wayne.", "CBC"),
    (23, "Germany summons Russia's envoy over a Kyiv embassy drone hit.", ""),
    (24, "Allies weigh cutting fuel supplies to Russia.", "Reuters"),
    (25, "Moscow demands release of a journalist held by US ICE.", ""),
    (26, "Russia's fake-call theory to shut Europe out of talks.", "Horizon"),
    (27, "MI6 chief: 600,000+ Russian troops killed; 1.6m casualties.", "Straits Times"),
    (28, "Saudi announces a military response against the Houthis; strikes hit Sanaa.", "Open Chronicle"),
    (29, "Tanker attacked near Fujairah; Red Sea shipping in doubt.", "Open Chronicle"),
    (30, "Mike Waltz named White House press secretary.", "NPR"),
    (31, "Lagarde unanimously chosen to lead the World Economic Forum.", "Horizon"),
    (32, "Trump pushes a $1.5 trillion defence budget.", "Open Chronicle"),
    (33, "Venezuela: Gonzalez returns after 2+ years in exile.", "Press Pass USA"),
    (34, "King Charles and tech leaders unveil principles on AI risks.", ""),
    (35, "Chess: Gukesh draws Game 9; Sindarov keeps a two-point lead.", "Sportstar"),
    (36, "Nepal declares 3,915 missing flood victims dead; toll tops 5,000.", ""),
    (37, "Tuam home: 21 more infant remains found.", ""),
    (38, "NZ recount upholds Labour's victory.", "Daily Digest"),
    (39, "Cuba: plane drops leaflets over Havana calling for elections.", "Independent"),
    (40, "Hackers force freezers to defrost at 700 French supermarkets.", "Unbiased"),
]

DATE_CHECK_LEFT = [
    "India rate rise to 6%: announced 4 Dec",
    "Ethiopia overhaul; Abiy to be president: approved 3 Dec",
    "Kyiv strikes kill 24: 4 Dec (Reuters)",
    "ICE shooting, San Antonio: 4 Dec; protests 5 Dec",
]
DATE_CHECK_RIGHT = [
    "US payrolls -6,000: reported 4 Dec (BLS)",
    "Mercosur summit opens: 4 Dec",
    "Michael Caine died 1 Dec, aged 93",
    "Senegal boat, 200+ feared dead: reported 2-3 Dec",
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, SEA)
    cv.box(x, y, w, h, NAVY, 1)
    # continents (coarse blobs)
    for (cx, cy, rx, ry) in [(150, 618, 92, 26), (262, 672, 30, 24),
                             (300, 588, 16, 9), (520, 600, 40, 13),
                             (496, 594, 7, 5), (525, 650, 44, 28),
                             (700, 614, 165, 28), (838, 640, 78, 20),
                             (896, 674, 38, 13)]:
        cv.ellipse(cx, cy, rx, ry, LAND)
    cv.text(x + 70, y + 12, "N. AMERICA", 1, GRAY)
    cv.text(x + 238, y + 100, "S. AMERICA", 1, GRAY)
    cv.text(x + 490, y + 4, "EUROPE", 1, GRAY)
    cv.text(x + 498, y + 74, "AFRICA", 1, GRAY)
    cv.text(x + 660, y + 4, "ASIA", 1, GRAY)
    cv.text(x + 856, y + 100, "AUSTRALIA", 1, GRAY)
    cv.text(x + 8, y + 4, "THE WORLD - 40 STORIES, 11 REGIONS, 6 CONTINENTS",
            1, NAVY)
    for num, px, py in PINS:
        cv.circle(px, py, 8, RED)
        cv.circle(px, py, 8, WHITE, fill=False)
        s = str(num)
        tx = px - 3 if len(s) == 1 else px - 6
        cv.text(tx, py - 3, s, 1, WHITE)


def draw_page():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, 6, RED)
    # eyebrow
    cv.text(10, 12, "THE WORLD IN ONE PICTURE", 2, NAVY)
    cv.text(398, 15, "40 STORIES - 11 REGIONS - 6 CONTINENTS", 1, RED)
    cv.text(714, 12, "SATURDAY 5 DECEMBER 2026", 2, NAVY)
    cv.hline(10, 32, W - 20, INK, 2)
    # headline, centred
    hy = 38
    for ln in HEADLINE:
        tw = cv.text_w(ln, 3)
        cv.text((W - tw) // 2, hy, ln, 3, INK)
        hy += 22
    # lede
    ly = text_block(cv, 10, 106, LEDE, 83, scale=2, color=RED, leading=15)
    # timeline strip
    ty, th = 150, 34
    for i, (lab, lines) in enumerate(TIMELINE):
        bx = 8 + i * 168
        cv.rect(bx, ty, 167, th, WHITE)
        cv.box(bx, ty, 167, th, LINE, 1)
        cv.text(bx + 5, ty + 3, lab, 1, RED)
        yy = ty + 13
        for ln in lines:
            cv.text(bx + 5, yy, ln, 1, INK)
            yy += 9
    # numbers strip
    ny, nh = 188, 34
    for i, (num, lab) in enumerate(NUMBERS):
        bx = 8 + i * 168
        cv.rect(bx, ny, 167, nh, NAVY)
        nw = cv.text_w(num, 2)
        cv.text(bx + (167 - nw) // 2, ny + 2, num, 2, GOLD)
        cv.text(bx + 5, ny + 22, lab, 1, WHITE)
    # big cards
    for i, (num, title, why, src) in enumerate(BIG):
        big_card(cv, 8 + i * 336, 226, 330, 166, num, title, why, src)
    # small cards: 5 per row, 2 rows
    for i, (num, title, src) in enumerate(SMALL):
        row, col = divmod(i, 5)
        small_card(cv, 8 + col * 202, 396 + row * 90, 198, 82,
                   num, title, src)
    # map
    draw_map(cv, 8, 570, 1008, 130)
    # AND ALSO briefs
    cv.text(10, 706, "AND ALSO", 2, RED)
    cv.hline(10, 724, W - 20, INK, 1)
    for i, (num, text, src) in enumerate(BRIEFS):
        col, row = divmod(i, 9)
        bx = 10 + col * 338
        by = 730 + row * 25
        full = "%d. %s" % (num, text)
        if src:
            full += " - " + src
        lines = wrap(full, 52)
        yy = by
        for ln in lines[:2]:
            cv.text(bx, yy, ln, 1, INK)
            yy += 9
    # footer: date check + how sure
    fy = 954
    cv.rect(8, fy, 690, 62, WHITE)
    cv.box(8, fy, 690, 62, LINE, 1)
    cv.text(14, fy + 4, "DATE CHECK - NOT 5 DECEMBER", 1, RED)
    for i, ln in enumerate(DATE_CHECK_LEFT):
        cv.text(14, fy + 16 + i * 9, ln, 1, INK)
    for i, ln in enumerate(DATE_CHECK_RIGHT):
        cv.text(360, fy + 16 + i * 9, ln, 1, INK)
    cv.rect(706, fy, 310, 62, WHITE)
    cv.box(706, fy, 310, 62, LINE, 1)
    cv.text(712, fy + 4, "HOW SURE", 1, RED)
    text_block(cv, 712, fy + 16,
               "CONFIRMED = official or several sources. REPORTED = one "
               "source. CLAIM = one side says so.",
               50, scale=1, color=INK, leading=9)
    cv.text(712, fy + 50, "Drawn by hand from the day's reporting.", 1, GRAY)
    return cv


def main():
    import os
    cv = draw_page()
    data = png_bytes(cv)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "wb") as f:
        f.write(data)
    print("entry.png: %d bytes" % len(data))


if __name__ == "__main__":
    main()

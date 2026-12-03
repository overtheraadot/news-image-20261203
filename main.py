"""news-image-20261203 -- account A (overtheraa).

A dense broadsheet front page summing up Thursday 3 December 2026:
47 dated stories across 10 regions, a world map with the day's hot
spots, and 17 small drawn scene vignettes.

Pure Python standard library only. No network, no Pillow, no external
fonts: this file carries its own 5x7 bitmap font and its own PNG
encoder (zlib + struct + binascii). Fully deterministic -- running it
twice writes byte-identical output.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png,
else ./out/entry.png. Canvas is 1024x1024, well under 1 MiB.
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (251, 247, 236)
PAPER2 = (244, 238, 222)
INK = (17, 17, 17)
GREY = (90, 88, 80)
RED = (176, 30, 30)
BLUE = (27, 58, 107)
TEAL = (14, 110, 110)
GOLD = (146, 104, 12)
GREEN = (34, 110, 54)
PURPLE = (96, 52, 130)
ORANGE = (176, 84, 12)
MAPSEA = (232, 240, 242)
MAPLAND = (168, 188, 198)
MAPLINE = (120, 145, 158)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, authored for this entry. Each glyph is 7 rows of
# 5 bits ('1' = ink). Covers A-Z, a-z, 0-9 and common punctuation.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
}

FONT.update({
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
})


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def circle(self, cx, cy, r, c, t=1):
        for a in range(360):
            x = int(cx + r * math.cos(math.radians(a)) + 0.5)
            y = int(cy + r * math.sin(math.radians(a)) + 0.5)
            for k in range(t):
                self.set(x + k, y, c)

    def text(self, x, y, s, scale, c, bold=False):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
                        if bold:
                            self.fill_rect(cx + col * scale + 1,
                                           y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx - x

    def text_center(self, cx, y, s, scale, c, bold=False):
        w = text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, c, bold)


# ---------------------------------------------------------------- icons
# Small geometric pictograms, each drawn inside an 18x18 box at (x, y).
def icon_missile(cv, x, y, c):
    cv.line(x + 3, y + 14, x + 13, y + 4, c)
    cv.line(x + 4, y + 15, x + 14, y + 5, c)
    cv.fill_rect(x + 13, y + 2, 4, 4, c)
    cv.line(x + 3, y + 14, x + 7, y + 16, c)
    cv.line(x + 4, y + 15, x + 8, y + 17, c)
    cv.disc(x + 3, y + 15, 2, RED)


def icon_rocket(cv, x, y, c):
    cv.fill_rect(x + 7, y + 4, 4, 9, c)
    cv.fill_rect(x + 8, y + 1, 2, 3, c)
    cv.fill_rect(x + 4, y + 10, 3, 3, c)
    cv.fill_rect(x + 11, y + 10, 3, 3, c)
    cv.disc(x + 9, y + 15, 2, RED)
    cv.fill_rect(x + 8, y + 2, 2, 2, PAPER)


def icon_boat(cv, x, y, c):
    cv.line(x + 9, y + 2, x + 9, y + 10, c)
    cv.fill_rect(x + 10, y + 3, 5, 4, RED)
    cv.fill_rect(x + 3, y + 10, 12, 3, c)
    cv.line(x + 2, y + 15, x + 6, y + 15, BLUE)
    cv.line(x + 8, y + 16, x + 12, y + 16, BLUE)
    cv.line(x + 12, y + 15, x + 16, y + 15, BLUE)


def icon_elephant(cv, x, y, c):
    cv.fill_rect(x + 3, y + 6, 10, 6, c)
    cv.disc(x + 12, y + 8, 3, c)
    cv.line(x + 14, y + 10, x + 14, y + 15, c)
    cv.fill_rect(x + 4, y + 12, 2, 5, c)
    cv.fill_rect(x + 10, y + 12, 2, 5, c)
    cv.fill_rect(x + 5, y + 4, 3, 3, c)


def icon_court(cv, x, y, c):
    cv.line(x + 9, y + 1, x + 2, y + 6, c)
    cv.line(x + 9, y + 1, x + 16, y + 6, c)
    cv.fill_rect(x + 2, y + 6, 14, 2, c)
    cv.fill_rect(x + 4, y + 8, 2, 6, c)
    cv.fill_rect(x + 8, y + 8, 2, 6, c)
    cv.fill_rect(x + 12, y + 8, 2, 6, c)
    cv.fill_rect(x + 2, y + 14, 14, 2, c)


def icon_ballot(cv, x, y, c):
    cv.fill_rect(x + 3, y + 7, 12, 9, c)
    cv.fill_rect(x + 4, y + 8, 10, 7, PAPER)
    cv.line(x + 7, y + 2, x + 10, y + 8, RED)
    cv.fill_rect(x + 6, y + 5, 2, 2, RED)
    cv.fill_rect(x + 5, y + 11, 8, 1, c)


def icon_tanker(cv, x, y, c):
    cv.fill_rect(x + 2, y + 9, 14, 4, c)
    cv.fill_rect(x + 4, y + 5, 4, 4, RED)
    cv.fill_rect(x + 9, y + 5, 4, 4, RED)
    cv.fill_rect(x + 14, y + 6, 2, 3, c)
    cv.line(x + 2, y + 15, x + 7, y + 15, BLUE)
    cv.line(x + 9, y + 16, x + 15, y + 16, BLUE)


def icon_runner(cv, x, y, c):
    cv.disc(x + 9, y + 3, 2, c)
    cv.line(x + 9, y + 5, x + 8, y + 10, c)
    cv.line(x + 8, y + 7, x + 4, y + 9, c)
    cv.line(x + 8, y + 7, x + 12, y + 5, c)
    cv.line(x + 8, y + 10, x + 4, y + 15, c)
    cv.line(x + 8, y + 10, x + 13, y + 13, c)


def icon_coin(cv, x, y, c, mark="$"):
    cv.circle(x + 9, y + 9, 8, c, 2)
    cv.text(x + 7, y + 6, mark, 1, c, bold=True)


def icon_satellite(cv, x, y, c):
    cv.fill_rect(x + 7, y + 7, 5, 4, c)
    cv.fill_rect(x + 1, y + 6, 4, 6, BLUE)
    cv.fill_rect(x + 13, y + 6, 4, 6, BLUE)
    cv.line(x + 9, y + 11, x + 12, y + 15, c)
    cv.disc(x + 13, y + 16, 1, RED)


def icon_bell(cv, x, y, c):
    cv.disc(x + 9, y + 6, 5, c)
    cv.fill_rect(x + 4, y + 6, 10, 5, c)
    cv.fill_rect(x + 3, y + 11, 12, 2, c)
    cv.disc(x + 9, y + 15, 2, GOLD)
    cv.fill_rect(x + 8, y + 1, 2, 2, c)


def icon_gavel(cv, x, y, c):
    cv.fill_rect(x + 3, y + 2, 7, 3, c)
    cv.fill_rect(x + 11, y + 8, 3, 2, c)
    cv.line(x + 9, y + 5, x + 14, y + 11, c)
    cv.line(x + 10, y + 6, x + 15, y + 12, c)
    cv.fill_rect(x + 2, y + 14, 14, 2, c)


def icon_flame(cv, x, y, c):
    cv.disc(x + 9, y + 11, 5, c)
    cv.fill_rect(x + 4, y + 8, 10, 5, c)
    cv.disc(x + 9, y + 5, 3, RED)
    cv.disc(x + 9, y + 12, 2, GOLD)


def icon_wave(cv, x, y, c):
    for k, yy in enumerate((5, 9, 13)):
        cv.line(x + 2, yy, x + 6, yy - 2, BLUE)
        cv.line(x + 6, yy - 2, x + 10, yy, BLUE)
        cv.line(x + 10, yy, x + 14, yy - 2, BLUE)
        cv.line(x + 14, yy - 2, x + 16, yy, BLUE)


def icon_shield(cv, x, y, c):
    cv.fill_rect(x + 4, y + 2, 10, 4, c)
    cv.fill_rect(x + 4, y + 6, 10, 4, c)
    cv.fill_rect(x + 6, y + 10, 6, 3, c)
    cv.fill_rect(x + 8, y + 13, 2, 2, c)
    cv.line(x + 6, y + 7, x + 8, y + 9, PAPER)
    cv.line(x + 8, y + 9, x + 12, y + 4, PAPER)


def icon_arch(cv, x, y, c):
    cv.fill_rect(x + 2, y + 6, 3, 10, c)
    cv.fill_rect(x + 13, y + 6, 3, 10, c)
    cv.line(x + 5, y + 6, x + 7, y + 3, GREEN)
    cv.line(x + 7, y + 3, x + 11, y + 3, GREEN)
    cv.line(x + 11, y + 3, x + 13, y + 6, GREEN)
    cv.line(x + 2, y + 16, x + 16, y + 16, GREEN)


def icon_flag(cv, x, y, c):
    cv.line(x + 4, y + 2, x + 4, y + 16, c)
    cv.fill_rect(x + 5, y + 2, 11, 7, RED)
    cv.disc(x + 10, y + 5, 2, GOLD)


ICONS = {
    "missile": icon_missile, "rocket": icon_rocket, "boat": icon_boat,
    "elephant": icon_elephant, "court": icon_court, "ballot": icon_ballot,
    "tanker": icon_tanker, "runner": icon_runner, "coin": icon_coin,
    "satellite": icon_satellite, "bell": icon_bell, "gavel": icon_gavel,
    "flame": icon_flame, "wave": icon_wave, "shield": icon_shield,
    "arch": icon_arch, "flag": icon_flag,
}

# ---------------------------------------------------------------- map
MAP_X, MAP_Y, MAP_W, MAP_H = 20, 188, 984, 96


def lonlat(lon, lat):
    x = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
    y = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
    return x, y


# Blocky continents, drawn as rectangles in map pixels (x, y, w, h).
CONTINENTS = [
    # North America
    (58, 8, 118, 16), (40, 24, 148, 18), (88, 42, 92, 14),
    (148, 42, 40, 24), (178, 62, 22, 10),
    # Greenland
    (208, 2, 26, 12),
    # South America
    (268, 50, 122, 12), (282, 62, 96, 13), (298, 75, 62, 12),
    (314, 86, 30, 10),
    # Europe
    (468, 12, 112, 15), (498, 2, 62, 11), (540, 25, 40, 9),
    (476, 8, 8, 8),
    # Africa
    (448, 31, 172, 17), (458, 48, 152, 18), (478, 66, 112, 14),
    (500, 80, 60, 10),
    # Middle East + Asia
    (598, 4, 300, 13), (618, 17, 322, 15), (698, 32, 222, 13),
    (820, 44, 118, 11), (898, 54, 60, 11), (758, 58, 50, 10),
    (640, 38, 58, 14), (918, 18, 10, 13),
    # Australia
    (803, 70, 100, 13), (818, 82, 70, 9),
]

# (number, name, lon, lat) -- the day's hot spots.
HOTSPOTS = [
    (1, "KYIV", 30, 50), (2, "BEIJING", 116, 40),
    (3, "WASHINGTON", -77, 39), (4, "LONDON", 0, 51),
    (5, "RIYADH", 47, 25), (6, "HORMUZ", 56, 26),
    (7, "DELHI", 77, 29), (8, "TOKYO", 139, 36),
    (9, "CAPE TOWN", 18, -34), (10, "LA PAZ", -68, -17),
    (11, "CANBERRA", 149, -35), (12, "PARIS", 2, 49),
]


# ---------------------------------------------------------------- stories
# (region, headline, summary, icon) -- 44 grid stories, all events of
# Thursday 3 December 2026. Headlines fit 2 lines, summaries 2 lines.
REGION_COLORS = {
    "UKRAINE": RED, "EUROPE": BLUE, "MIDDLE EAST": ORANGE,
    "EAST ASIA": (160, 40, 90), "MARKETS": GOLD, "SOUTH ASIA": TEAL,
    "N. AMERICA": GREEN, "LATIN AMERICA": (120, 72, 20),
    "AFRICA": PURPLE, "WORLD": GREY,
}

LEADS = [
    ("UKRAINE", "RUSSIAN STRIKES KILL 25 ACROSS UKRAINE",
     "Missiles rain on Kyiv and Kharkiv: 9 dead in the capital, 6 at a "
     "bus terminal. German embassy hit.", "missile"),
    ("EAST ASIA", "KIM ENDS BEIJING VISIT",
     "Xi vows firm support as Kim wraps up his state visit, pausing in "
     "Tianjin on the way home.", "flag"),
    ("WORLD", "TRIBUTES FOR BUFFETT",
     "The world mourns Warren Buffett, dead at 96 -- the investor known "
     "as the Oracle of Omaha.", "coin"),
]

STORIES = [
    ("UKRAINE", "9 DEAD IN KYIV, 6 IN KHARKIV",
     "Bus terminal struck in Kharkiv as Russia pounds cities across Ukraine.", None),
    ("UKRAINE", "ZELENSKY AT THE FRONT",
     "President visits troops in Zaporizhzhia as peace talks stall.", None),
    ("UKRAINE", "CONSULATE HIT IN KYIV",
     "Germany's consulate damaged in the strikes on the capital.", None),
    ("EUROPE", "US PEACE PLAN BRIEFED",
     "Kushner and Witkoff brief the Senate; Democrats criticise terms.", None),
    ("EUROPE", "RUBIO: WAR MAY SPREAD",
     "US warns of a wider war; Poland may shoot down Russian missiles.", None),
    ("EUROPE", "EU BOARDS SHADOW-FLEET SHIP",
     "Suspected Russian oil ship stopped in the Arabian Sea.", None),
    ("EUROPE", "BERLIN GIVES EUR 33M MORE",
     "Germany pledges fresh defence aid for Ukraine through NATO.", None),
    ("EUROPE", "ASSAD AIDE SENT TO FRANCE",
     "Bassam Hassan extradited to face trial over crimes in Syria.", None),
    ("EUROPE", "FRANCE POVERTY AT 30-YR HIGH",
     "Poverty rate highest since 1996, official figures show.", None),
    ("EUROPE", "EMBASSY DAMAGED IN KYIV",
     "Germany's embassy hit as strikes pound the Ukrainian capital.", None),
    ("EUROPE", "UNESCO HONOURS CHRISTMAS EVE",
     "Polish and Lithuanian Christmas Eve traditions join heritage list.", "bell"),
    ("MIDDLE EAST", "ARROW 4 PASSES FIRST TEST",
     "Israel's new missile interceptor flies its first test flight.", "shield"),
    ("MIDDLE EAST", "LAPID MOVES TO OUST NETANYAHU",
     "Opposition leader seeks a majority to bring down the government.", None),
    ("MIDDLE EAST", "SAUDI EXECUTES FOUR MEN",
     "Four Bangladeshis executed over a kidnapping case.", None),
    ("MIDDLE EAST", "MISSILE PAD DESTROYED",
     "Saudi-led coalition hits a ballistic missile site in Yemen.", None),
    ("MIDDLE EAST", "TANKERS ABLAZE OFF HORMUZ",
     "Two oil tankers burn after a mine collision in the strait.", "tanker"),
    ("EAST ASIA", "KIM PAUSES IN TIANJIN",
     "North Korean leader stops in Tianjin on his way home from Beijing.", None),
    ("EAST ASIA", "CHINA TESTED SPACE WEAPON",
     "Pentagon says Beijing tested a weapon in orbit.", "satellite"),
    ("EAST ASIA", "DUTCH PM SLAMS CHIP CURBS",
     "US export curbs on China called very unwise; ASML caught in middle.", None),
    ("EAST ASIA", "NVIDIA BOSS GRILLED",
     "Huang questioned in Congress over a China spy case.", None),
    ("EAST ASIA", "CHINA REJECTS US WARNING",
     "Beijing says US business risk advisory distorts reality.", None),
    ("EAST ASIA", "UK SUMMONS CHINA ENVOY",
     "London protests after a stun-baton threat.", None),
    ("MARKETS", "YEN CRASHES PAST 160",
     "Yen breaks 160 per dollar; Japan warns of bold action.", "coin"),
    ("SOUTH ASIA", "KASHMIR PROTESTS ROAD WORK",
     "Residents protest Indian road building at a Himalayan glacial lake.", None),
    ("SOUTH ASIA", "MODI BILLS CLEAR HURDLE",
     "Bills to expand parliament pass their first vote.", "ballot"),
    ("N. AMERICA", "TRUMP WANTS $1.5T DEFENCE",
     "President urges Congress to pass a record defence budget.", None),
    ("N. AMERICA", "COURT SPLIT ON RIFLE BANS",
     "Supreme Court divided over state assault-rifle bans.", "court"),
    ("N. AMERICA", "CALIFORNIA SUES KALSHI",
     "State challenges sports betting on the prediction market.", None),
    ("N. AMERICA", "EPSTEIN DEAL APPROVED",
     "Court approves a $35M settlement from the Epstein estate.", None),
    ("N. AMERICA", "JOHN WAYNE NAME ROW",
     "Trump condemns stripping the actor's name from a California airport.", None),
    ("N. AMERICA", "FLOODS HIT CALIFORNIA",
     "Storms flood southern California and northern Mexico.", "wave"),
    ("LATIN AMERICA", "LA PAZ STRIKE, DAY 3",
     "Transport strike enters a third day; police use tear gas.", None),
    ("LATIN AMERICA", "CHILE FREES FRENCH ATHLETES",
     "Judge frees athletes held over geoglyph photos.", "gavel"),
    ("LATIN AMERICA", "EX-FIRST LADY CHARGED",
     "Paraguay charges a former first lady over the Ueno bank collapse.", None),
    ("LATIN AMERICA", "RUNNER CRITICAL AFTER CRASH",
     "British runner Mike Humphries hurt in a crash in Colombia.", "runner"),
    ("AFRICA", "224 FEARED DEAD AT SEA",
     "Migrant boat sinks off Mauritania; about 300 were aboard.", "boat"),
    ("AFRICA", "122 BODIES IN PARLOUR PROBE",
     "Cape Town funeral parlour inquiry finds 122 bodies.", None),
    ("AFRICA", "41 ELEPHANTS DIE",
     "Elephants found dead in Botswana's Kalahari reserve.", "elephant"),
    ("AFRICA", "UGANDA MOURNS CHAMELEONE",
     "Music icon dies days before his farewell concert.", None),
    ("AFRICA", "FARMAAJO URGES CALM",
     "Ex-president calls for an end to clan fighting in Middle Shabelle.", None),
    ("AFRICA", "AID ENDS FOR DEPORTEES",
     "UN agency ends aid to US deportees stranded in Cameroon.", None),
    ("WORLD", "BBC REVIEWS ITS COVERAGE",
     "Broadcaster opens a review of Israel-Palestine reporting.", None),
    ("WORLD", "HEATWAVE GRIPS AUSTRALIA",
     "Extreme heat settles over eastern Australia.", "flame"),
    ("WORLD", "WILDLIFE BRIDGE OPENS",
     "World's largest wildlife ecoduct opens in California.", "arch"),
]


def draw_masthead(cv):
    cv.hline(14, 8, 996, INK, 3)
    cv.text(20, 18, "47 STORIES", 1, GREY, bold=True)
    cv.text(1024 - 20 - text_width("10 REGIONS", 1), 18, "10 REGIONS", 1,
            GREY, bold=True)
    cv.text_center(512, 16, "THE WORLD IN ONE DAY", 4, INK, bold=True)
    cv.text_center(512, 52, "THURSDAY 3 DECEMBER 2026", 3, RED, bold=True)
    cv.hline(14, 80, 996, INK, 2)
    cv.hline(14, 84, 996, GREY, 1)


def draw_lead(cv):
    y, h, w = 90, 76, 328
    for i, (region, headline, summary, icon) in enumerate(LEADS):
        x = 14 + i * (w + 6)
        color = REGION_COLORS[region]
        cv.fill_rect(x, y, w, h, (253, 252, 248))
        cv.rect(x, y, w, h, INK, 1)
        cv.fill_rect(x, y, w, 13, color)
        cv.text(x + 6, y + 3, "LEAD  -  " + region, 1, PAPER, bold=True)
        ICONS[icon](cv, x + 8, y + 20, color)
        for j, line in enumerate(wrap_text(headline, w - 46, 2)):
            cv.text(x + 32, y + 18 + j * 16, line, 2, INK, bold=True)
        for j, line in enumerate(wrap_text(summary, w - 16, 1)):
            cv.text(x + 8, y + 52 + j * 9, line, 1, INK)


def draw_map(cv):
    cv.text(16, 172, "THE WORLD AT A GLANCE", 1, INK, bold=True)
    cv.text(1024 - 16 - text_width("12 HOT SPOTS -- 3 DECEMBER 2026", 1),
            172, "12 HOT SPOTS -- 3 DECEMBER 2026", 1, GREY, bold=True)
    cv.fill_rect(MAP_X, MAP_Y, MAP_W, MAP_H, MAPSEA)
    cv.rect(MAP_X, MAP_Y, MAP_W, MAP_H, INK, 1)
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = lonlat(lon, 75)
        cv.vline(gx, MAP_Y + 1, MAP_H - 2, (205, 220, 224), 1)
    for lat in (30, -30):
        _, gy = lonlat(0, lat)
        cv.hline(MAP_X + 1, gy, MAP_W - 2, (205, 220, 224), 1)
    for (rx, ry, rw, rh) in CONTINENTS:
        cv.fill_rect(MAP_X + rx, MAP_Y + ry, rw, rh, MAPLAND)
        cv.rect(MAP_X + rx, MAP_Y + ry, rw, rh, MAPLINE, 1)
    labels = {"KYIV": (10, -4), "BEIJING": (10, -4), "WASHINGTON": (10, -4),
              "TOKYO": (10, -4), "CAPE TOWN": (10, -4),
              "CANBERRA": (-62, -4)}
    # London and Paris sit almost on top of each other: nudge their
    # discs apart and draw a short leader back to the true spot.
    nudges = {4: (0, -13), 12: (16, 12)}
    for num, name, lon, lat in HOTSPOTS:
        cx, cy = lonlat(lon, lat)
        dx, dy = nudges.get(num, (0, 0))
        if (dx, dy) != (0, 0):
            cv.line(cx, cy, cx + dx, cy + dy, RED)
            cx, cy = cx + dx, cy + dy
        cv.disc(cx, cy, 8, RED)
        cv.circle(cx, cy, 8, PAPER, 1)
        num_s = str(num)
        cv.text(cx - text_width(num_s, 1) // 2, cy - 3, num_s, 1, PAPER,
                bold=True)
        if name in labels:
            dx, dy = labels[name]
            cv.text(cx + dx, cy + dy, name, 1, INK, bold=True)
    legend = ("  ".join("%d %s" % (n, nm) for n, nm, _, _ in HOTSPOTS))
    cv.text_center(512, 288, legend, 1, GREY)


def draw_grid(cv):
    y0, row_h, col_w = 300, 62, 243
    xs = [14, 265, 516, 767]
    for idx, (region, headline, summary, icon) in enumerate(STORIES):
        row, col = divmod(idx, 4)
        bx = xs[col]
        by = y0 + row * row_h
        color = REGION_COLORS[region]
        cv.text(bx, by, region, 1, color, bold=True)
        if icon:
            ICONS[icon](cv, bx + col_w - 20, by - 2, color)
        for j, line in enumerate(wrap_text(headline, col_w, 2)):
            cv.text(bx, by + 11 + j * 16, line, 2, INK, bold=True)
        for j, line in enumerate(wrap_text(summary, col_w, 1)):
            cv.text(bx, by + 43 + j * 9, line, 1, INK)
    for r in range(1, 11):
        cv.hline(14, y0 + r * row_h - 2, 996, (214, 208, 192), 1)
    for x in (261, 512, 763):
        cv.vline(x, y0, 11 * row_h - 2, (214, 208, 192), 1)


def draw_footer(cv):
    cv.hline(14, 984, 996, INK, 2)
    cv.text_center(512, 992,
                   "THURSDAY 3 DECEMBER 2026  -  47 STORIES  -  10 REGIONS",
                   1, INK, bold=True)
    cv.text_center(512, 1004,
                   "One day's world news, drawn from the day's reporting.",
                   1, GREY)


# ---------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_map(cv)
    draw_grid(cv)
    draw_footer(cv)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or ""
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "./out"
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        outdir = "./out"
        os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""World News in One Image - 27 November 2026.

Draws a 1024x1024 PNG from scratch, Python standard library only.
No network, no files read, no external fonts: a 5x7 bitmap font is
embedded below. Run: python3 main.py  ->  entry.png in
$MAKEFUN_OUTPUT_DIR when set, a writable /output, or this directory.

Layout (new for 27 Nov): header band, full-width hero band on top
(Duterte ICC trial), 2x2 grid below (G20, Zaporizhzhia, Japan Tobacco,
Trump on markets). Differs from 22 Nov (hero left column + 2x2 right),
23 Nov (left column + right stacked), 24 Nov (top row 2 + bottom row 3),
25 Nov (header + hero + middle 2 + bottom 2), 26 Nov (header + left
hero column + right 2x2 grid).

Stories (all Reuters, first published Fri 27 Nov 2026, read in full):
1. Duterte ICC trial opens Mon 30 Nov - 85 murders + 2 attempted,
   up to 30,000 killed, 500+ victims represented, life in prison if
   convicted, 2nd former leader before the ICC.
2. Trump: Putin can come to G20, Dec 14-15 Florida.
3. IAEA seeks local ceasefire to repair Zaporizhzhia power link -
   both lines down for the 28th time, diesel generators running.
4. Japan Tobacco +2% on Imperial Brands takeover talk - Altria eyes
   all-cash bid, Imperial +13.8% Thu, $33.93bn valuation.
5. Trump: Wednesday's market had him briefly "concerned" - Nasdaq
   -4% early Wed, recovered by the close, Huang back as Nvidia CEO.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

INK = (16, 20, 28)
NAVY = (20, 30, 52)
PAPER = (244, 241, 232)
WHITE = (255, 255, 255)
GOLD = (201, 162, 39)
GOLD_DK = (160, 124, 24)
RED = (176, 42, 42)
GREEN = (31, 122, 74)
BLUE = (28, 68, 128)
GREY = (110, 112, 120)
LIGHT = (226, 222, 210)

# 5x7 bitmap font: each glyph is 5 column bytes, LSB = top row.
FONT = {
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x00, 0x00, 0x5F, 0x00, 0x00),
    '"': (0x00, 0x07, 0x00, 0x07, 0x00),
    '#': (0x14, 0x7F, 0x14, 0x7F, 0x14),
    '$': (0x24, 0x2A, 0x7F, 0x2A, 0x12),
    '%': (0x23, 0x13, 0x08, 0x64, 0x62),
    '&': (0x36, 0x49, 0x55, 0x22, 0x50),
    "'": (0x00, 0x05, 0x03, 0x00, 0x00),
    '(': (0x00, 0x1C, 0x22, 0x41, 0x00),
    ')': (0x00, 0x41, 0x22, 0x1C, 0x00),
    '*': (0x14, 0x08, 0x3E, 0x08, 0x14),
    '+': (0x08, 0x08, 0x3E, 0x08, 0x08),
    ',': (0x00, 0x50, 0x30, 0x00, 0x00),
    '-': (0x08, 0x08, 0x08, 0x08, 0x08),
    '.': (0x00, 0x60, 0x60, 0x00, 0x00),
    '/': (0x20, 0x10, 0x08, 0x04, 0x02),
    '0': (0x3E, 0x51, 0x49, 0x45, 0x3E),
    '1': (0x00, 0x42, 0x7F, 0x40, 0x00),
    '2': (0x42, 0x61, 0x51, 0x49, 0x46),
    '3': (0x21, 0x41, 0x45, 0x4B, 0x31),
    '4': (0x18, 0x14, 0x12, 0x7F, 0x10),
    '5': (0x27, 0x45, 0x45, 0x45, 0x39),
    '6': (0x3C, 0x4A, 0x49, 0x49, 0x30),
    '7': (0x01, 0x71, 0x09, 0x05, 0x03),
    '8': (0x36, 0x49, 0x49, 0x49, 0x36),
    '9': (0x06, 0x49, 0x49, 0x29, 0x1E),
    ':': (0x00, 0x36, 0x36, 0x00, 0x00),
    ';': (0x00, 0x56, 0x36, 0x00, 0x00),
    '<': (0x08, 0x14, 0x22, 0x41, 0x00),
    '=': (0x14, 0x14, 0x14, 0x14, 0x14),
    '>': (0x00, 0x41, 0x22, 0x14, 0x08),
    '?': (0x02, 0x01, 0x51, 0x09, 0x06),
    '@': (0x32, 0x49, 0x79, 0x41, 0x3E),
    'A': (0x7E, 0x11, 0x11, 0x11, 0x7E),
    'B': (0x7F, 0x49, 0x49, 0x49, 0x36),
    'C': (0x3E, 0x41, 0x41, 0x41, 0x22),
    'D': (0x7F, 0x41, 0x41, 0x22, 0x1C),
    'E': (0x7F, 0x49, 0x49, 0x49, 0x41),
    'F': (0x7F, 0x09, 0x09, 0x09, 0x01),
    'G': (0x3E, 0x41, 0x49, 0x49, 0x7A),
    'H': (0x7F, 0x08, 0x08, 0x08, 0x7F),
    'I': (0x00, 0x41, 0x7F, 0x41, 0x00),
    'J': (0x20, 0x40, 0x41, 0x3F, 0x01),
    'K': (0x7F, 0x08, 0x14, 0x22, 0x41),
    'L': (0x7F, 0x40, 0x40, 0x40, 0x40),
    'M': (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    'N': (0x7F, 0x04, 0x08, 0x10, 0x7F),
    'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
    'P': (0x7F, 0x09, 0x09, 0x09, 0x06),
    'Q': (0x3E, 0x41, 0x51, 0x21, 0x5E),
    'R': (0x7F, 0x09, 0x19, 0x29, 0x46),
    'S': (0x46, 0x49, 0x49, 0x49, 0x31),
    'T': (0x01, 0x01, 0x7F, 0x01, 0x01),
    'U': (0x3F, 0x40, 0x40, 0x40, 0x3F),
    'V': (0x1F, 0x20, 0x40, 0x20, 0x1F),
    'W': (0x3F, 0x40, 0x38, 0x40, 0x3F),
    'X': (0x63, 0x14, 0x08, 0x14, 0x63),
    'Y': (0x07, 0x08, 0x70, 0x08, 0x07),
    'Z': (0x61, 0x51, 0x49, 0x45, 0x43),
    '[': (0x00, 0x7F, 0x41, 0x41, 0x00),
    '\\': (0x02, 0x04, 0x08, 0x10, 0x20),
    ']': (0x00, 0x41, 0x41, 0x7F, 0x00),
    '^': (0x04, 0x02, 0x01, 0x02, 0x04),
    '_': (0x40, 0x40, 0x40, 0x40, 0x40),
    '`': (0x00, 0x01, 0x02, 0x04, 0x00),
    'a': (0x20, 0x54, 0x54, 0x54, 0x78),
    'b': (0x7F, 0x48, 0x44, 0x44, 0x38),
    'c': (0x38, 0x44, 0x44, 0x44, 0x20),
    'd': (0x38, 0x44, 0x44, 0x48, 0x7F),
    'e': (0x38, 0x54, 0x54, 0x54, 0x18),
    'f': (0x08, 0x7E, 0x09, 0x01, 0x02),
    'g': (0x0C, 0x52, 0x52, 0x52, 0x3E),
    'h': (0x7F, 0x08, 0x04, 0x04, 0x78),
    'i': (0x00, 0x44, 0x7D, 0x40, 0x00),
    'j': (0x20, 0x40, 0x44, 0x3D, 0x00),
    'k': (0x7F, 0x10, 0x28, 0x44, 0x00),
    'l': (0x00, 0x41, 0x7F, 0x40, 0x00),
    'm': (0x7C, 0x04, 0x18, 0x04, 0x78),
    'n': (0x7C, 0x08, 0x04, 0x04, 0x78),
    'o': (0x38, 0x44, 0x44, 0x44, 0x38),
    'p': (0x7C, 0x14, 0x14, 0x14, 0x08),
    'q': (0x08, 0x14, 0x14, 0x18, 0x7C),
    'r': (0x7C, 0x08, 0x04, 0x04, 0x08),
    's': (0x48, 0x54, 0x54, 0x54, 0x20),
    't': (0x04, 0x3F, 0x44, 0x40, 0x20),
    'u': (0x3C, 0x40, 0x40, 0x20, 0x7C),
    'v': (0x1C, 0x20, 0x40, 0x20, 0x1C),
    'w': (0x3C, 0x40, 0x30, 0x40, 0x3C),
    'x': (0x44, 0x28, 0x10, 0x28, 0x44),
    'y': (0x0C, 0x50, 0x50, 0x50, 0x3C),
    'z': (0x44, 0x64, 0x54, 0x4C, 0x44),
    '{': (0x00, 0x08, 0x36, 0x41, 0x00),
    '|': (0x00, 0x00, 0x7F, 0x00, 0x00),
    '}': (0x00, 0x41, 0x36, 0x08, 0x00),
    '~': (0x10, 0x08, 0x08, 0x10, 0x08),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill(x0, y0, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, t=2):
        for deg in range(0, 360, 2):
            a = math.radians(deg)
            self.fill(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                      t, t, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), c)

    def text_width(self, s, txt):
        return len(txt) * 6 * s - s if txt else 0

    def text(self, x, y, s, txt, c):
        for ci, ch in enumerate(txt):
            cols = FONT.get(ch, FONT['?'])
            ox = x + ci * 6 * s
            for col, bits in enumerate(cols):
                for row in range(7):
                    if bits & (1 << row):
                        self.fill(ox + col * s, y + row * s, s, s, c)
        return x + self.text_width(s, txt)

    def text_checked(self, x, y, s, txt, c, x0, x1):
        # headline guard: fail loudly instead of overflowing a panel
        w = self.text_width(s, txt)
        if x < x0 or x + w > x1:
            raise ValueError(
                "text overflow: %r x=%d w=%d limit %d..%d" % (txt, x, w, x0, x1))
        return self.text(x, y, s, txt, c)


def write_png(path, cv):
    raw = b"".join(b"\x00" + bytes(cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3])
                   for y in range(cv.h))

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def draw():
    cv = Canvas(W, H, PAPER)

    # ---- header band ----
    cv.fill(0, 0, W, 88, INK)
    cv.text(24, 16, 4, "WORLD NEWS IN ONE IMAGE", WHITE)
    cv.text(24, 56, 2, "FRIDAY 27 NOVEMBER 2026", GOLD)
    cv.fill(0, 88, W, 4, GOLD)
    cv.fill(868, 14, 132, 60, GOLD)
    tw = cv.text_width(2, "5 STORIES")
    cv.text(868 + (132 - tw) // 2, 37, 2, "5 STORIES", INK)

    # ---- hero band: Duterte ICC trial ----
    cv.fill(8, 100, 1008, 312, NAVY)
    cv.fill(8, 100, 1008, 4, GOLD)
    cv.text(32, 120, 2, "THE HAGUE  |  WAR CRIMES TRIAL", GOLD)
    cv.text_checked(32, 148, 6, "DUTERTE FACES JUSTICE", WHITE, 32, 1000)
    cv.text(32, 218, 3, "ICC TRIAL OPENS MONDAY 30 NOV", GOLD)
    stats = [
        (32, "85", "MURDERS CHARGED"),
        (272, "30,000", "DEATH TOLL CLAIMED"),
        (512, "500+", "VICTIMS IN COURT"),
        (752, "LIFE", "IF CONVICTED"),
    ]
    for sx, num, lab in stats:
        cv.text(sx, 268, 5, num, WHITE)
        cv.text(sx, 316, 2, lab, LIGHT)
    cv.text_checked(32, 372, 2,
                    "2ND FORMER LEADER BEFORE THE ICC, AFTER GBAGBO  |  SOURCES: REUTERS",
                    LIGHT, 32, 1000)
    # scales of justice, right of the hero headline (clear zone x 780..1000)
    cv.fill(888, 140, 6, 100, GOLD)
    cv.fill(800, 140, 180, 6, GOLD)
    cv.fill(814, 146, 3, 54, GOLD)
    cv.fill(963, 146, 3, 54, GOLD)
    cv.poly([(800, 200), (830, 200), (822, 224), (808, 224)], GOLD)
    cv.poly([(950, 200), (980, 200), (972, 224), (958, 224)], GOLD)
    cv.fill(880, 240, 22, 6, GOLD)

    # ---- 2x2 grid ----
    panels = [
        # x, y, accent, kicker, headline, body lines, motif
        (8, 424, BLUE, "USA  |  RUSSIA  |  G20 SUMMIT",
         "PUTIN CAN COME TO G20",
         ["TRUMP: IF HE WANTED TO COME,", "HE CERTAINLY CAN",
          "SUMMIT DEC 14-15, FLORIDA", "KREMLIN: NO DECISION YET"],
         "globe"),
        (516, 424, RED, "UKRAINE  |  NUCLEAR SAFETY",
         "IAEA SEEKS CEASEFIRE",
         ["BOTH POWER LINES DOWN", "28TH TIME SINCE WAR BEGAN",
          "DIESEL GENERATORS RUNNING", "GROSSI: EXTREMELY PRECARIOUS"],
         "tower"),
        (8, 720, GREEN, "JAPAN  |  TOBACCO",
         "JT +2% ON TAKEOVER TALK",
         ["ALTRIA EYES ALL-CASH BID", "IMPERIAL +13.8% THU",
          "$33.93BN VALUATION", "TOPIX +1% EARLY"],
         "bars"),
        (516, 720, GOLD_DK, "USA  |  MARKETS",
         "A LITTLE CONCERNED",
         ["TRUMP ON WEDNESDAY'S DIP", "NASDAQ -4% EARLY WED",
          "RECOVERED BY THE CLOSE", "HUANG BACK AS NVIDIA CEO"],
         "vee"),
    ]
    for (px, py, acc, kick, head, lines, motif) in panels:
        cv.fill(px, py, 500, 288, WHITE)
        cv.fill(px, py, 500, 10, acc)
        cv.fill(px, py + 10, 500, 2, INK)
        cv.text(px + 16, py + 28, 2, kick, acc)
        cv.text_checked(px + 16, py + 56, 3, head, INK, px + 16, px + 484)
        for i, ln in enumerate(lines):
            cv.text(px + 16, py + 100 + i * 26, 2, ln, INK)
        mx = px + 330
        my = py + 210
        if motif == "globe":
            cv.circle(mx + 70, my + 32, 32, BLUE, 3)
            cv.hline(mx + 38, my + 32, 64, BLUE, 3)
            cv.line(mx + 42, my + 12, mx + 98, my + 52, BLUE, 3)
        elif motif == "tower":
            cv.poly([(mx + 30, my + 64), (mx + 44, my + 4),
                     (mx + 70, my + 4), (mx + 84, my + 64)], RED)
            cv.poly([(mx + 108, my + 64), (mx + 96, my + 34),
                     (mx + 108, my + 34), (mx + 92, my + 64)], GOLD)
        elif motif == "bars":
            for i, bh in enumerate((18, 32, 46, 62)):
                cv.fill(mx + 12 + i * 34, my + 64 - bh, 24, bh, GREEN)
        elif motif == "vee":
            cv.line(mx + 10, my + 10, mx + 70, my + 58, RED, 4)
            cv.line(mx + 70, my + 58, mx + 140, my + 6, GREEN, 4)
            cv.line(mx + 140, my + 6, mx + 122, my + 6, GREEN, 4)
            cv.line(mx + 140, my + 6, mx + 140, my + 24, GREEN, 4)

    return cv


def output_path():
    # The grader mounts the repo read-only at /bot and hands us a
    # writable /output (MAKEFUN_OUTPUT_DIR=/output); writing to the
    # cwd fails there, so honour the env var first, then a writable
    # /output, then the script's own directory for plain local runs.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return os.path.join("/output", "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


if __name__ == "__main__":
    cv = draw()
    out = output_path()
    write_png(out, cv)
    print("wrote %s 1024x1024" % out)

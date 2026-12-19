#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

A deterministic, stdlib-only 1024x1024 PNG: an orange cat caught with
one paw planted on an oversized keyboard, the other paw raised in
denial, gibberish glowing on the monitor behind it, and a very
unconvincing "NOT ME!" in a speech bubble.
"""
import math
import os
import struct
import zlib

W = H = 1024

# Palette: deep teal room, warm orange cat, cream screen, red alert.
INK = (24, 18, 32)
ROOM = (18, 62, 78)
ROOM_DARK = (12, 42, 56)
SCREEN = (238, 246, 220)
SCREEN_EDGE = (28, 34, 52)
CODE = (28, 110, 96)
CODE_RED = (204, 48, 52)
ALERT = (214, 40, 48)
WHITE = (255, 252, 244)
CAT = (244, 146, 44)
CAT_LIGHT = (255, 190, 96)
CAT_CREAM = (255, 232, 196)
CAT_DARK = (196, 96, 24)
PINK = (244, 130, 150)
KEY = (52, 58, 84)
KEY_TOP = (84, 94, 128)
KEY_HOT = (255, 206, 64)
DESK = (92, 58, 44)
DROP = (110, 200, 240)

# 5x7 pixel font, rows top to bottom, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    ";": [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    " ": ["....."] * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, x0), min(W - 1, x1)
        y0, y1 = max(0, y0), min(H - 1, y1)
        if x1 < x0 or y1 < y0:
            return
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def rounded(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.ellipse(cx, cy, r, r, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            if not 0 <= y < H:
                continue
            t = (y - cy) / ry if ry else 0
            if abs(t) > 1:
                continue
            dx = int(rx * (1 - t * t) ** 0.5)
            self.rect(cx - dx, y, cx + dx, y, color)

    def outlined_ellipse(self, cx, cy, rx, ry, fill, outline=INK, ow=10):
        self.ellipse(cx, cy, rx + ow, ry + ow, outline)
        self.ellipse(cx, cy, rx, ry, fill)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), y, int(nodes[i + 1]), y, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = max(1, width // 2)
        for s in range(steps + 1):
            x = int(x0 + (x1 - x0) * s / steps)
            y = int(y0 + (y1 - y0) * s / steps)
            self.ellipse(x, y, r, r, color)

    def text_width(self, s, scale, spacing=None):
        if spacing is None:
            spacing = scale
        return len(s) * (5 * scale + spacing) - spacing

    def text(self, x, y, s, scale, color, spacing=None):
        if spacing is None:
            spacing = scale
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + gx * scale + scale - 1,
                                  y + gy * scale + scale - 1, color)
            cx += 5 * scale + spacing
        return cx

    def centered_text(self, cx, y, s, scale, color, spacing=None):
        w = self.text_width(s, scale, spacing)
        self.text(cx - w // 2, y, s, scale, color, spacing)


def draw(c):
    # Room.
    c.rect(0, 0, W - 1, H - 1, ROOM)
    for x in range(0, W, 128):
        c.rect(x, 0, x + 3, 799, (22, 72, 90))

    # ---- Alert banner across the very top (sized to fit, not clip). ----
    c.rect(0, 0, W - 1, 92, ALERT)
    c.rect(0, 92, W - 1, 102, INK)
    c.centered_text(512, 22, "ALERT: 47 FILES DELETED!", 7, WHITE, spacing=4)

    # ---- Monitor behind the cat. ----
    c.rounded(48, 118, 976, 580, 34, INK)
    c.rounded(66, 136, 958, 562, 26, SCREEN_EDGE)
    c.rounded(84, 154, 940, 544, 18, SCREEN)
    for i, col in enumerate((ALERT, KEY_HOT, CODE)):
        c.ellipse(122 + i * 44, 186, 14, 14, col)
    c.rect(84, 214, 940, 220, (198, 214, 190))
    # Gibberish sits in the clear strip above the cat's head, fully
    # readable: exactly what a cat parked on the keys types.
    c.text(112, 234, "ASDFGHJKL;;;;", 6, CODE, spacing=4)
    c.text(112, 292, "QWERTYUIOP!!", 6, CODE_RED, spacing=4)
    # A third line down the left edge, beside the head.
    c.text(112, 470, "ZZZZ", 6, CODE, spacing=4)
    c.text(112, 522, ";;;;", 6, CODE, spacing=4)
    # Trash can with a red X: the 47 files, gone.
    c.polygon([(104, 392), (172, 392), (162, 452), (114, 452)], INK)
    c.polygon([(112, 400), (164, 400), (156, 444), (120, 444)], (150, 160, 180))
    c.rect(98, 378, 178, 392, INK)
    c.line(118, 404, 158, 440, 10, ALERT)
    c.line(158, 404, 118, 440, 10, ALERT)

    # ---- Desk. ----
    c.rect(0, 800, W - 1, 1023, DESK)
    c.rect(0, 800, W - 1, 814, INK)

    # ---- Cat body (behind keyboard, in front of monitor). ----
    c.line(156, 806, 88, 646, 66, INK)
    c.line(156, 806, 88, 646, 46, CAT)
    c.line(108, 706, 72, 696, 16, CAT_DARK)
    c.line(128, 762, 90, 756, 16, CAT_DARK)
    c.outlined_ellipse(420, 726, 296, 196, CAT, ow=12)
    c.ellipse(420, 782, 186, 118, CAT_LIGHT)

    # ---- Giant head, lowered so the gibberish stays visible. ----
    for pts, inner in (
        ([(196, 486), (226, 252), (396, 386)], [(240, 448), (256, 316), (350, 392)]),
        ([(644, 486), (614, 252), (444, 386)], [(600, 448), (584, 316), (490, 392)]),
    ):
        c.polygon([(x + (14 if x < 420 else -14), y - 8) for x, y in pts], INK)
        c.polygon(pts, CAT)
        c.polygon(inner, PINK)
    c.outlined_ellipse(420, 512, 262, 216, CAT, ow=13)
    for x in (348, 420, 492):
        c.line(x, 310, x, 378, 20, CAT_DARK)
    c.ellipse(420, 622, 164, 100, CAT_CREAM)
    for x0, y0, x1, y1 in ((188, 556, 262, 572), (196, 612, 266, 608),
                           (652, 556, 578, 572), (644, 612, 574, 608)):
        c.line(x0, y0, x1, y1, 15, CAT_DARK)

    # Eyes: huge, pupils slid sideways toward the raised paw (guilty).
    for cx in (314, 526):
        c.outlined_ellipse(cx, 498, 64, 74, WHITE, ow=9)
        c.ellipse(cx + 30, 512, 29, 41, INK)
        c.ellipse(cx + 40, 494, 11, 14, WHITE)
    # Raised innocent brows.
    c.line(252, 398, 364, 378, 17, INK)
    c.line(588, 398, 476, 378, 17, INK)
    # Nose + tiny shocked mouth.
    c.polygon([(396, 590), (444, 590), (420, 618)], PINK)
    c.line(420, 618, 420, 638, 9, INK)
    c.outlined_ellipse(420, 668, 29, 34, (120, 40, 52), ow=8)
    c.ellipse(420, 682, 15, 13, PINK)
    # Whiskers.
    for x0, y0, x1, y1 in ((292, 606, 146, 574), (292, 636, 152, 652),
                           (548, 606, 694, 574), (548, 636, 688, 652)):
        c.line(x0, y0, x1, y1, 8, WHITE)

    # Sweat drop of pure innocence, clear of the bubble and paw.
    c.polygon([(688, 368), (718, 428), (658, 428)], INK)
    c.polygon([(688, 382), (710, 424), (666, 424)], DROP)
    c.ellipse(688, 424, 24, 22, DROP)

    # ---- Oversized keyboard; all three rows fit inside the frame. ----
    c.rounded(36, 788, 988, 1012, 30, INK)
    c.rounded(54, 806, 970, 994, 24, KEY)
    rows = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM"]
    key_w, key_h, gap = 82, 50, 8
    for r, row in enumerate(rows):
        total = len(row) * key_w + (len(row) - 1) * gap
        x = 512 - total // 2
        y = 818 + r * (key_h + 8)
        for ch in row:
            hot = ch in "ASDF" and r == 1
            c.rounded(x, y, x + key_w, y + key_h, 12, INK)
            c.rounded(x + 4, y + 4, x + key_w - 4, y + key_h - 8, 10,
                      KEY_HOT if hot else KEY_TOP)
            tw = c.text_width(ch, 5, 0)
            c.text(x + (key_w - tw) // 2, y + 8, ch, 5, INK, spacing=0)
            x += key_w + gap

    # ---- Guilty paw planted squarely on the home-row keys. ----
    c.line(322, 716, 396, 880, 126, INK)
    c.line(322, 716, 396, 880, 100, CAT)
    c.line(330, 772, 398, 756, 16, CAT_DARK)
    c.outlined_ellipse(404, 896, 110, 62, CAT, ow=11)
    for dx in (-58, 0, 58):
        c.line(404 + dx, 852, 404 + dx, 900, 10, INK)
    for dx in (-58, 0, 58):
        c.ellipse(404 + dx, 932, 22, 14, PINK)
    # Key-press impact stars around the planted paw.
    for cx, cy in ((246, 880), (562, 866), (288, 962)):
        for dx, dy in ((0, -26), (0, 26), (-26, 0), (26, 0)):
            c.line(cx, cy, cx + dx, cy + dy, 9, KEY_HOT)

    # ---- Other paw raised high in denial, palm out. ----
    c.line(624, 724, 806, 574, 114, INK)
    c.line(624, 724, 806, 574, 90, CAT)
    for r in (128, 162):
        for deg in range(-58, 40, 4):
            a = math.radians(deg)
            c.ellipse(int(828 + r * math.cos(a)), int(466 + r * math.sin(a)),
                      7, 7, WHITE)
    c.outlined_ellipse(828, 466, 96, 108, CAT_CREAM, ow=12)
    c.ellipse(828, 500, 40, 32, PINK)
    for dx, dy in ((-58, -34), (-20, -56), (20, -56), (58, -34)):
        c.ellipse(828 + dx, 466 + dy, 19, 24, PINK)

    # ---- Speech bubble: the denial itself, both words inside it. ----
    c.polygon([(606, 262), (696, 186), (722, 282)], INK)
    c.polygon([(612, 256), (692, 198), (710, 274)], WHITE)
    c.rounded(556, 112, 992, 340, 44, INK)
    c.rounded(570, 126, 978, 326, 38, WHITE)
    c.centered_text(774, 146, "NOT", 12, INK, spacing=9)
    c.centered_text(774, 146 + 12 * 7 + 16, "ME!", 12, ALERT, spacing=9)


def encode_png(c):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    canvas = Canvas()
    draw(canvas)
    png = encode_png(canvas)
    assert len(png) <= 1024 * 1024, "PNG exceeds 1 MiB"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print(f"wrote {path} ({len(png)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()

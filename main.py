#!/usr/bin/env python3
"""It Wasn't Me - a cat caught on the keyboard, denying everything.
Standard library only: shapes are rasterised into a bytearray and the
1024x1024 PNG is written by hand with zlib + struct.
"""
import os
import struct
import zlib
import math

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def polygon(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def polyline(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


# 5x7 bitmap font (rows top to bottom, '#' = ink)
FONT = {
    'A': ".###./#...#/#...#/#####/#...#/#...#/#...#",
    'B': "####./#...#/#...#/####./#...#/#...#/####.",
    'C': ".####/#..../#..../#..../#..../#..../.####",
    'D': "####./#...#/#...#/#...#/#...#/#...#/####.",
    'E': "#####/#..../#..../####./#..../#..../#####",
    'F': "#####/#..../#..../####./#..../#..../#....",
    'G': ".####/#..../#..../#.###/#...#/#...#/.###.",
    'H': "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    'I': "#####/..#../..#../..#../..#../..#../#####",
    'J': "..###/...#./...#./...#./...#./#..#./.##..",
    'K': "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    'L': "#..../#..../#..../#..../#..../#..../#####",
    'M': "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    'N': "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    'O': ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    'P': "####./#...#/#...#/####./#..../#..../#....",
    'Q': ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    'R': "####./#...#/#...#/####./#.#../#..#./#...#",
    'S': ".####/#..../#..../.###./....#/....#/####.",
    'T': "#####/..#../..#../..#../..#../..#../..#..",
    'U': "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    'V': "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    'W': "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    'X': "#...#/.#.#./..#../..#../..#../.#.#./#...#",
    'Y': "#...#/#...#/.#.#./..#../..#../..#../..#..",
    'Z': "#####/....#/...#./..#../.#.../#..../#####",
    '0': ".###./#..##/#.#.#/##..#/#...#/#...#/.###.",
    '1': "..#../.##../..#../..#../..#../..#../#####",
    '2': ".###./#...#/....#/...#./..#../.#.../#####",
    '3': "#####/...#./..#../...#./....#/#...#/.###.",
    '4': "...#./..##./.#.#./#..#./#####/...#./...#.",
    '5': "#####/#..../####./....#/....#/#...#/.###.",
    '6': ".###./#..../#..../####./#...#/#...#/.###.",
    '7': "#####/....#/...#./..#../..#../..#../..#..",
    '8': ".###./#...#/#...#/.###./#...#/#...#/.###.",
    '9': ".###./#...#/#...#/.####/....#/....#/.###.",
    ' ': "...../...../...../...../...../...../.....",
    '?': ".###./#...#/....#/...#./..#../...../..#..",
    '!': "..#../..#../..#../..#../..#../...../..#..",
    '.': "...../...../...../...../...../...../..#..",
    ',': "...../...../...../...../...../..#../.#...",
    ';': "...../..#../...../...../...../.##../#....",
    ':': "...../..#../...../...../...../..#../.....",
    '-': "...../...../...../#####/...../...../.....",
    '[': "..###/..#../..#../..#../..#../..#../..###",
    ']': "###../..#../..#../..#../..#../..#../###..",
    '>': "#..../.#.../..#../...#./..#../.#.../#....",
    "'": "..#../..#../.#.../...../...../...../.....",
    '*': "...../#.#.#/.###./#####/.###./#.#.#/.....",
}


def text(x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split('/')
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == '#':
                    rect(cx + col * scale, y + r * scale,
                         cx + (col + 1) * scale - 1,
                         y + (r + 1) * scale - 1, c)
        cx += 6 * scale
    return cx - x


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def text_c(cx, y, s, scale, c):
    text(cx - text_w(s, scale) // 2, y, s, scale, c)


INK = (43, 32, 48)
ORANGE = (246, 146, 52)
ORANGE_D = (210, 98, 28)
CREAM = (255, 240, 210)
PINK = (245, 116, 144)
WHITE = (255, 255, 255)
RED = (224, 49, 49)
YELLOW = (255, 205, 45)
BLUE_D = (28, 52, 96)


def outlined_ellipse(cx, cy, rx, ry, fill, ow=10):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, fill)


def draw_background():
    for y in range(H):
        t = y / H
        c = (int(255 - 28 * t), int(222 - 62 * t), int(170 - 52 * t))
        rect(0, y, W - 1, y, c)
    for cx, cy, r in ((90, 300, 70), (955, 560, 85), (70, 640, 55),
                       (500, 90, 48)):
        for yy in range(cy - r, cy + r + 1):
            dx = math.sqrt(max(0, r * r - (yy - cy) ** 2))
            for xx in range(int(cx - dx), int(cx + dx) + 1):
                blend(xx, yy, WHITE, 0.16)
    rect(0, 938, W - 1, H - 1, (146, 92, 62))
    rect(0, 938, W - 1, 952, (116, 68, 44))


def draw_monitor():
    # stand
    rect(735, 470, 795, 545, INK)
    rrect(650, 535, 880, 568, 16, INK)
    # frame + screen
    rrect(540, 48, 988, 492, 30, INK)
    rrect(570, 78, 958, 462, 18, (205, 238, 255))
    rect(570, 78, 958, 112, (150, 205, 240))
    for i, c in enumerate((RED, YELLOW, (70, 190, 110))):
        circle(600 + i * 42, 95, 12, c)
    # the gibberish the paw has typed, big and glowing
    for i, s in enumerate(("ASDFJKL;;;", "QWERTYUIOP", "ZXCVBNM;;;")):
        text(598, 128 + i * 52, s, 5, BLUE_D)
    # the twist: a dialog the paw is about to confirm
    rrect(642, 292, 940, 448, 18, INK)
    rrect(652, 302, 930, 438, 14, WHITE)
    text_c(791, 316, "DELETE ALL", 4, RED)
    text_c(791, 350, "FILES?", 4, RED)
    rrect(676, 392, 772, 432, 10, RED)
    text_c(724, 400, "YES", 3, WHITE)
    rrect(792, 392, 888, 432, 10, (170, 178, 195))
    text_c(840, 400, "NO", 3, INK)
    # paw-shaped cursor hovering over YES
    ellipse(758, 388, 17, 14, PINK)
    for dx, dy in ((-20, -16), (-7, -22), (7, -22), (20, -16)):
        circle(758 + dx, 388 + dy, 8, PINK)
    polygon([(768, 398), (768, 434), (780, 422), (788, 440),
             (798, 436), (790, 418), (806, 418)], INK)


def draw_speech():
    polygon([(268, 118), (330, 196), (214, 140)], INK)
    polygon([(264, 112), (318, 182), (218, 132)], WHITE)
    outlined_ellipse(178, 82, 168, 60, WHITE, 8)
    text_c(178, 58, "ME? NO!", 6, INK)


def draw_cat_body():
    # tail curling up on the right, striped
    pts = [(625, 770), (760, 765), (845, 705), (855, 625)]
    polyline(pts, 74, INK)
    polyline(pts, 54, ORANGE)
    for x, y in ((790, 738), (850, 668)):
        line(x - 24, y + 10, x + 24, y - 12, 16, ORANGE_D)
    # body
    outlined_ellipse(385, 735, 305, 255, ORANGE, 11)
    ellipse(385, 790, 185, 165, CREAM)
    for x0, y0, x1, y1 in ((118, 660, 185, 690), (112, 730, 180, 745),
                           (600, 640, 660, 675)):
        line(x0, y0, x1, y1, 20, ORANGE_D)


def draw_cat_head():
    # ears (ink outline layer, orange, pink inner)
    for pts in ([(190, 320), (228, 108), (368, 222)],
                [(428, 222), (566, 108), (602, 320)]):
        cx = sum(p[0] for p in pts) / 3
        cy = sum(p[1] for p in pts) / 3
        big = [(cx + (x - cx) * 1.10, cy + (y - cy) * 1.10) for x, y in pts]
        polygon(big, INK)
        polygon(pts, ORANGE)
        inner = [(cx + (x - cx) * 0.52, cy + (y - cy) * 0.52 + 18)
                 for x, y in pts]
        polygon(inner, PINK)
    outlined_ellipse(395, 415, 268, 228, ORANGE, 11)
    # forehead stripes
    for x in (330, 395, 460):
        line(x, 205, x + (x - 395) // 6, 262, 20, ORANGE_D)
    # cheek stripes
    for x0, y0, x1, y1 in ((150, 470, 215, 485), (155, 525, 218, 528),
                           (640, 470, 575, 485), (635, 525, 572, 528)):
        line(x0, y0, x1, y1, 16, ORANGE_D)
    # rosy cheeks
    ellipse(215, 520, 46, 30, (250, 170, 140))
    ellipse(575, 520, 46, 30, (250, 170, 140))
    # muzzle
    ellipse(395, 535, 148, 88, CREAM)
    # huge innocent eyes, pupils slid sideways toward the viewer
    for cx in (300, 490):
        outlined_ellipse(cx, 405, 70, 86, WHITE, 8)
        circle(cx + 30, 392, 31, INK)
        circle(cx + 42, 378, 11, WHITE)
        circle(cx + 18, 408, 6, WHITE)
    # raised worried brows
    arc(300, 318, 72, 40, 198, 342, 13, INK)
    arc(490, 318, 72, 40, 198, 342, 13, INK)
    # nose + tiny denying "o" mouth
    polygon([(362, 500), (428, 500), (395, 536)], PINK)
    line(395, 536, 395, 552, 8, INK)
    outlined_ellipse(395, 578, 19, 25, (120, 40, 55), 6)
    # whiskers
    for x0, y0, x1, y1 in ((300, 525, 95, 480), (300, 552, 90, 552),
                           (305, 578, 115, 625), (490, 525, 695, 480),
                           (490, 552, 700, 552), (485, 578, 675, 625)):
        line(x0, y0, x1, y1, 11, INK)
        line(x0, y0, x1, y1, 6, WHITE)


def draw_raised_paw():
    # "wasn't me" paw held up on the left, beans showing
    line(195, 665, 112, 512, 96, INK)
    line(195, 665, 112, 512, 74, ORANGE)
    outlined_ellipse(102, 468, 64, 76, ORANGE, 10)
    ellipse(102, 492, 30, 24, PINK)
    for dx, dy in ((-38, -38), (-13, -52), (13, -52), (38, -38)):
        ellipse(102 + dx, 468 + dy, 13, 17, PINK)
    # little denial motion arcs
    arc(102, 468, 108, 118, 150, 235, 10, INK)
    arc(102, 468, 108, 118, 305, 390, 10, INK)


def draw_keyboard():
    rrect(52, 778, 976, 988, 36, (30, 26, 40))
    rrect(42, 760, 966, 972, 36, (52, 58, 82))
    rows = ("QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,.;")
    for r, row in enumerate(rows):
        y = 784 + r * 50
        for i, ch in enumerate(row):
            x = 70 + i * 88
            glow = i in (5, 9) or (r == 1 and 6 <= i <= 8)
            depressed = glow
            yy = y + (7 if depressed else 0)
            rrect(x, yy, x + 72, yy + 40, 9,
                  YELLOW if glow else (238, 240, 248))
            if ch not in ",.;":
                text_c(x + 36, yy + 10, ch, 3,
                       RED if glow else (90, 98, 125))
    # bottom row with a wide spacebar
    for x, wdt in ((70, 110), (196, 110), (322, 330), (668, 110),
                   (794, 144)):
        rrect(x, 934, x + wdt, 960, 9, (238, 240, 248))


def draw_pressed_paw():
    # the guilty paw, still planted on the glowing keys
    line(565, 665, 655, 798, 98, INK)
    line(565, 665, 655, 798, 76, ORANGE)
    for sx, sy in ((560, 800), (772, 790), (800, 870), (540, 885)):
        polygon([(sx, sy - 26), (sx + 8, sy - 8), (sx + 26, sy),
                 (sx + 8, sy + 8), (sx, sy + 26), (sx - 8, sy + 8),
                 (sx - 26, sy), (sx - 8, sy - 8)], YELLOW)
    outlined_ellipse(668, 838, 98, 64, ORANGE, 10)
    for i, dx in enumerate((-66, -23, 23, 66)):
        outlined_ellipse(668 + dx, 888, 25, 30, ORANGE, 7)
        ellipse(668 + dx, 900, 11, 13, PINK)


def render():
    draw_background()
    draw_monitor()
    draw_cat_body()
    draw_cat_head()
    draw_raised_paw()
    draw_speech()
    draw_keyboard()
    draw_pressed_paw()


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    render()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()

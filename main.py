#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Caption-free 1024x1024 PNG drawn with the Python standard library only.
Scene: a small red twin-bell alarm clock on the left is ringing itself
hoarse -- bells shaking, sweat flying, blasting a brass trumpet -- while
an enormous orange cat occupies the whole right side of the rug, fast
asleep with one paw folded over its ear. Maximum effort, zero effect.

Writes entry.png into $MAKEFUN_OUTPUT_DIR (default /output).
"""

import math
import os
import struct
import zlib

SIZE = 1024

# Palette: warm morning room, one loud red accent, one huge orange cat.
WALL = (252, 240, 216)
WALL_SHADE = (243, 226, 192)
FLOOR = (219, 178, 128)
FLOOR_LINE = (196, 152, 104)
RUG_OUT = (172, 76, 66)
RUG_IN = (198, 110, 92)
RUG_DOT = (232, 190, 150)
SKY = (186, 222, 244)
WOOD = (146, 104, 74)
SUN = (250, 196, 64)
CAT = (242, 142, 46)
CAT_DARK = (212, 102, 26)
CAT_LIGHT = (255, 176, 92)
CREAM = (255, 241, 216)
PINK = (248, 176, 168)
NOSE = (226, 108, 118)
INK = (54, 42, 38)
RED = (208, 48, 44)
RED_DARK = (168, 34, 34)
FACE = (255, 252, 244)
BRASS = (246, 192, 62)
BRASS_DARK = (214, 154, 36)
SWEAT = (92, 164, 224)
SOUND = (84, 148, 214)
MOUTH = (122, 32, 32)
TONGUE = (242, 132, 142)
WHISKER = (122, 92, 70)
ZZZ = (120, 140, 190)


class Canvas:
    """Tiny RGB raster with the handful of stamps this scene needs."""

    def __init__(self, size):
        self.size = size
        self.buf = bytearray(size * size * 3)

    def dot(self, x, y, color):
        x = int(round(x))
        y = int(round(y))
        if 0 <= x < self.size and 0 <= y < self.size:
            i = (y * self.size + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.size, y1)):
            row = y * self.size * 3
            for x in range(max(0, x0), min(self.size, x1)):
                i = row + x * 3
                self.buf[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            span = 1.0 - ((y - cy) / ry) ** 2
            if span < 0:
                continue
            half = rx * math.sqrt(span)
            for x in range(int(cx - half), int(cx + half) + 1):
                self.dot(x, y, color)

    def stroke(self, x0, y0, x1, y1, width, color):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = width / 2.0
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, color)

    def arc(self, cx, cy, radius, width, color, start_deg, end_deg):
        steps = max(24, int(radius * abs(end_deg - start_deg) / 40))
        prev = None
        for s in range(steps + 1):
            ang = math.radians(start_deg + (end_deg - start_deg) * s / steps)
            point = (cx + radius * math.cos(ang), cy + radius * math.sin(ang))
            if prev is not None:
                self.stroke(prev[0], prev[1], point[0], point[1], width, color)
            prev = point

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            crossings = []
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    crossings.append(ax + (y - ay) * (bx - ax) / (by - ay))
            crossings.sort()
            for i in range(0, len(crossings) - 1, 2):
                for x in range(int(crossings[i]), int(crossings[i + 1]) + 1):
                    self.dot(x, y, color)

    def save_png(self, path):
        raw = b"".join(
            b"\x00" + bytes(self.buf[y * self.size * 3:(y + 1) * self.size * 3])
            for y in range(self.size)
        )

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.size, self.size, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


def draw_room(c):
    c.fill_rect(0, 0, SIZE, 706, WALL)
    c.fill_rect(0, 660, SIZE, 706, WALL_SHADE)          # skirting shadow
    c.fill_rect(0, 706, SIZE, SIZE, FLOOR)
    for x in range(90, SIZE, 170):                      # floor boards
        c.stroke(x, 712, x - 46, SIZE, 5, FLOOR_LINE)
    c.stroke(0, 706, SIZE, 706, 6, FLOOR_LINE)
    # Oval rug under both actors, dotted rim.
    c.ellipse(548, 886, 478, 122, RUG_OUT)
    c.ellipse(548, 886, 406, 94, RUG_IN)
    for k in range(28):
        ang = math.radians(k * 360 / 28)
        c.ellipse(548 + 442 * math.cos(ang), 886 + 108 * math.sin(ang), 9, 6, RUG_DOT)
    # Morning window, top right: the sun is up, the cat is not.
    c.fill_rect(748, 66, 976, 334, SKY)
    c.ellipse(918, 142, 44, 44, SUN)
    c.ellipse(806, 262, 58, 24, FACE)
    c.ellipse(856, 248, 44, 20, FACE)
    for rect in [(748, 66, 976, 90), (748, 310, 976, 334), (748, 66, 772, 334),
                 (952, 66, 976, 334), (850, 66, 872, 334), (748, 188, 976, 206)]:
        c.fill_rect(*rect, WOOD)


def draw_cat(c):
    # Body: one huge curled loaf filling the right half of the rug.
    c.ellipse(706, 806, 292, 132, CAT)
    c.ellipse(706, 852, 252, 86, CAT_DARK)              # belly shadow
    c.ellipse(700, 788, 268, 104, CAT)
    c.ellipse(664, 756, 190, 62, CAT_LIGHT)             # back highlight
    for dx, tilt in [(-120, -12), (-20, -2), (86, 10)]:
        c.arc(706 + dx, 806, 112, 10, CAT_DARK, 232 + tilt, 292 + tilt)  # stripes
    # Tail curling round the front, striped tip.
    c.arc(884, 838, 108, 46, CAT, -46, 196)
    c.arc(884, 838, 108, 18, CAT_DARK, 116, 196)
    c.arc(884, 838, 108, 14, CREAM, 168, 196)
    # Front paw stretched out, cream toes.
    c.ellipse(562, 896, 102, 40, CAT_DARK)
    c.ellipse(562, 888, 100, 40, CAT)
    c.ellipse(638, 892, 34, 30, CREAM)
    for dx in (-14, 6, 24):
        c.stroke(638 + dx, 870, 638 + dx, 888, 5, CAT_DARK)
    # Head resting left, ears up but eyes firmly shut.
    c.polygon([(402, 722), (388, 616), (472, 678)], CAT)
    c.polygon([(492, 678), (560, 610), (566, 720)], CAT)
    c.polygon([(416, 702), (408, 646), (452, 684)], PINK)
    c.polygon([(510, 682), (544, 640), (548, 702)], PINK)
    c.ellipse(480, 772, 112, 94, CAT)
    c.ellipse(480, 812, 60, 42, CREAM)                  # muzzle
    c.arc(426, 762, 27, 10, INK, 18, 162)               # closed eyes
    c.arc(528, 762, 27, 10, INK, 18, 162)
    c.polygon([(466, 790), (494, 790), (480, 806)], NOSE)
    c.arc(480, 812, 21, 7, INK, 24, 156)                # contented mouth
    c.ellipse(398, 800, 20, 13, PINK)                   # blush
    c.ellipse(562, 800, 20, 13, PINK)
    for side in (-1, 1):                                # whiskers
        for dy in (-13, 0, 13):
            c.stroke(480 + side * 46, 800 + dy, 480 + side * 146, 794 + dy * 2,
                     5, WHISKER)
    # The killing detail: one paw folded right over the near ear.
    c.stroke(624, 782, 550, 682, 60, CAT_DARK)
    c.stroke(624, 782, 550, 682, 46, CAT)
    c.ellipse(542, 676, 44, 36, CAT_DARK)
    c.ellipse(542, 672, 42, 34, CAT)
    c.ellipse(542, 668, 27, 20, CREAM)
    for dx in (-16, 0, 16):
        c.stroke(542 + dx, 654, 542 + dx, 672, 5, CAT_DARK)
    # Sleep bubbles drifting up, growing as they rise (no text in frame).
    for cx, cy, r in [(632, 584, 17), (700, 486, 26), (782, 372, 38)]:
        c.ellipse(cx, cy, r, r, ZZZ)
        c.ellipse(cx, cy, r - 7, r - 7, WALL)
        c.ellipse(cx - r // 3, cy - r // 3, max(3, r // 5), max(3, r // 5), FACE)


def draw_clock(c):
    cx, cy = 208, 700
    # Legs and feet, mid-jump.
    c.stroke(cx - 68, cy + 100, cx - 108, cy + 182, 21, INK)
    c.stroke(cx + 68, cy + 100, cx + 108, cy + 182, 21, INK)
    c.ellipse(cx - 116, cy + 190, 36, 15, INK)
    c.ellipse(cx + 116, cy + 190, 36, 15, INK)
    # Twin brass bells and the hammer between them.
    c.stroke(cx - 58, cy - 102, cx - 98, cy - 142, 17, INK)
    c.stroke(cx + 58, cy - 102, cx + 98, cy - 142, 17, INK)
    c.ellipse(cx - 108, cy - 130, 60, 44, BRASS)
    c.ellipse(cx + 108, cy - 130, 60, 44, BRASS)
    c.ellipse(cx - 126, cy - 146, 22, 13, FACE)
    c.ellipse(cx + 90, cy - 146, 22, 13, FACE)
    c.stroke(cx, cy - 118, cx - 26, cy - 162, 10, INK)
    c.ellipse(cx - 30, cy - 166, 17, 17, RED_DARK)
    # Body and face.
    c.ellipse(cx, cy, 132, 132, RED)
    c.ellipse(cx, cy, 132, 132, RED)
    c.arc(cx, cy, 126, 12, RED_DARK, 30, 150)
    c.ellipse(cx, cy, 108, 108, FACE)
    for k in range(12):                                 # hour ticks
        ang = math.radians(k * 30)
        big = k % 3 == 0
        r0 = 76 if big else 84
        c.stroke(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang),
                 cx + 97 * math.cos(ang), cy + 97 * math.sin(ang),
                 10 if big else 7, INK)
    # Hands at seven sharp: wake-up time, allegedly.
    c.stroke(cx, cy, cx + 4, cy - 80, 14, INK)
    c.stroke(cx, cy, cx + 64, cy + 34, 14, INK)
    c.ellipse(cx, cy, 14, 14, RED)
    # Frantic face: squeezed eyes, shouting mouth.
    c.stroke(cx - 56, cy - 44, cx - 22, cy - 30, 10, INK)
    c.stroke(cx - 56, cy - 16, cx - 22, cy - 30, 10, INK)
    c.stroke(cx + 56, cy - 44, cx + 22, cy - 30, 10, INK)
    c.stroke(cx + 56, cy - 16, cx + 22, cy - 30, 10, INK)
    c.ellipse(cx, cy + 60, 27, 34, MOUTH)
    c.ellipse(cx, cy + 80, 17, 13, TONGUE)
    # Left arm waving a little red flag of surrender.
    c.stroke(cx - 116, cy + 34, cx - 186, cy - 56, 23, RED)
    c.stroke(cx - 186, cy - 56, cx - 186, cy - 156, 10, INK)
    c.polygon([(cx - 186, cy - 156), (cx - 186, cy - 102), (cx - 116, cy - 129)], RED)
    # Right arm holding the trumpet to its mouth-side, aimed at the cat.
    c.stroke(cx + 116, cy + 40, cx + 188, cy + 34, 23, RED)
    c.fill_rect(cx + 150, cy + 22, cx + 204, cy + 38, BRASS_DARK)
    c.polygon([(cx + 196, cy + 2), (cx + 196, cy + 58), (cx + 298, cy + 30)], BRASS)
    c.ellipse(cx + 296, cy + 30, 13, 30, BRASS_DARK)
    # Sound arcs rolling off the bell toward the sleeper.
    for radius in (58, 102, 146):
        c.arc(cx + 308, cy + 30, radius, 14, SOUND, -50, 50)
    # Sweat drops and shake lines: effort, everywhere.
    for sx, sy in [(58, 478), (336, 466), (104, 428), (302, 416), (196, 398)]:
        c.ellipse(sx, sy, 14, 21, SWEAT)
        c.polygon([(sx - 13, sy - 8), (sx + 13, sy - 8), (sx, sy - 40)], SWEAT)
    for mx, my, ang in [(48, 548, -32), (366, 548, 32), (64, 628, -62), (352, 632, 62)]:
        rad = math.radians(ang)
        c.stroke(mx, my, mx + 46 * math.cos(rad), my + 46 * math.sin(rad), 11, INK)


def main():
    canvas = Canvas(SIZE)
    draw_room(canvas)
    draw_cat(canvas)
    draw_clock(canvas)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = canvas.save_png(path)
    print(f"entry.png {SIZE}x{SIZE} {size} bytes -> {path}")


if __name__ == "__main__":
    main()

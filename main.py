#!/usr/bin/env python3
"""Grandpa napping through his surprise birthday - flat vector illustration."""
import math
import os
import struct
import sys
import zlib

OUT = (43, 31, 29)
CREAM = (247, 228, 187)
RED = (216, 58, 54)
TEAL = (42, 164, 158)
YELLOW = (245, 196, 66)
SKIN = (240, 180, 139)
WHITE = (255, 250, 240)
GREEN = (111, 154, 122)
PURPLE = (143, 98, 166)
BLUE = (63, 115, 168)
PINK = (238, 127, 157)
FLOOR = (169, 104, 60)


class Canvas:
    def __init__(self, w=1024, h=1024, ss=2):
        self.w, self.h, self.ss = w, h, ss
        self.iw, self.ih = w * ss, h * ss
        self.p = bytearray(self.iw * self.ih * 3)

    def _span(self, y, x0, x1, cb):
        if y < 0 or y >= self.ih:
            return
        x0 = max(0, int(x0)); x1 = min(self.iw, int(x1))
        if x1 <= x0:
            return
        i = (y * self.iw + x0) * 3
        self.p[i:i + (x1 - x0) * 3] = cb * (x1 - x0)

    def rect(self, x0, y0, x1, y1, c):
        s = self.ss; cb = bytes(c)
        ya, yb = max(0, int(y0 * s)), min(self.ih, int(y1 * s))
        xa, xb = max(0, int(x0 * s)), min(self.iw, int(x1 * s))
        for y in range(ya, yb):
            self._span(y, xa, xb, cb)

    def ellipse(self, cx, cy, rx, ry, c):
        s = self.ss; cb = bytes(c)
        cx, cy, rx, ry = cx * s, cy * s, rx * s, ry * s
        if rx <= 0 or ry <= 0:
            return
        ya = max(0, int(math.floor(cy - ry))); yb = min(self.ih - 1, int(math.ceil(cy + ry)))
        for y in range(ya, yb + 1):
            dy = (y + 0.5 - cy) / ry
            if abs(dy) >= 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            self._span(y, cx - dx, cx + dx, cb)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        s = self.ss; cb = bytes(c)
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        x0, y0, x1, y1, r = x0 * s, y0 * s, x1 * s, y1 * s, r * s
        ya, yb = max(0, int(y0)), min(self.ih - 1, int(y1))
        for y in range(ya, yb + 1):
            yc = y + 0.5
            if yc < y0 + r:
                d = r - (yc - y0)
            elif yc > y1 - r:
                d = yc - (y1 - r)
            else:
                d = 0
            inset = r - math.sqrt(max(0.0, r * r - d * d)) if d > 0 else 0
            self._span(y, x0 + inset, x1 - inset, cb)

    def poly(self, pts, c):
        s = self.ss; cb = bytes(c)
        p = [(x * s, y * s) for x, y in pts]
        n = len(p)
        if n < 3:
            return
        ya = max(0, int(math.floor(min(y for _, y in p))))
        yb = min(self.ih - 1, int(math.ceil(max(y for _, y in p))))
        for y in range(ya, yb + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1 = p[i]; x2, y2 = p[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, xs[i], xs[i + 1], cb)

    def line(self, x0, y0, x1, y1, w, c):
        dx, dy = x1 - x0, y1 - y0
        d = math.hypot(dx, dy)
        if d < 1e-6:
            self.circle(x0, y0, w / 2, c); return
        nx, ny = -dy / d * w / 2, dx / d * w / 2
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], c)
        self.circle(x0, y0, w / 2, c); self.circle(x1, y1, w / 2, c)

    def stroke(self, pts, w, c, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        for i in range(len(seq) - 1):
            self.line(seq[i][0], seq[i][1], seq[i + 1][0], seq[i + 1][1], w, c)
        for x, y in pts:
            self.circle(x, y, w / 2, c)

    def se(self, cx, cy, rx, ry, fill, ow=0, outline=OUT):
        if ow:
            self.ellipse(cx, cy, rx + ow, ry + ow, outline)
        self.ellipse(cx, cy, rx, ry, fill)

    def sr(self, x0, y0, x1, y1, r, fill, ow=0, outline=OUT):
        if ow:
            owc = ow
            self.rrect(x0 - owc, y0 - owc, x1 + owc, y1 + owc, r + owc, outline)
        self.rrect(x0, y0, x1, y1, r, fill)

    def sp(self, pts, fill, ow=0, outline=OUT):
        if ow:
            self.stroke(pts, ow * 2, outline, closed=True)
        self.poly(pts, fill)

    def downsample(self):
        w, h, ss, iw = self.w, self.h, self.ss, self.iw
        out = bytearray(w * h * 3)
        p = self.p
        if ss == 2:
            for y in range(h):
                r0 = (2 * y) * iw * 3; r1 = (2 * y + 1) * iw * 3
                o = y * w * 3
                for x in range(w):
                    a = r0 + x * 6; b = r1 + x * 6
                    out[o] = (p[a] + p[a + 3] + p[b] + p[b + 3] + 2) >> 2
                    out[o + 1] = (p[a + 1] + p[a + 4] + p[b + 1] + p[b + 4] + 2) >> 2
                    out[o + 2] = (p[a + 2] + p[a + 5] + p[b + 2] + p[b + 5] + 2) >> 2
                    o += 3
        else:
            out[:] = p
        return out


def write_png(path, w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def draw_background(c):
    c.rect(0, 0, 1024, 1024, CREAM)
    # soft wall panels
    for x in range(60, 1024, 150):
        c.rect(x, 130, x + 5, 728, (241, 218, 173))
    c.rect(0, 728, 1024, 764, (228, 200, 150))
    c.line(0, 728, 1024, 728, 8, OUT)
    c.rect(0, 760, 1024, 1024, FLOOR)
    for yy in (842, 922):
        c.line(0, yy, 1024, yy, 6, (126, 74, 42))
    for i, x in enumerate(range(90, 1024, 190)):
        y0 = 764 if i % 2 == 0 else 846
        y1 = 838 if i % 2 == 0 else 918
        c.line(x, y0, x, y1, 5, (126, 74, 42))
    c.line(0, 762, 1024, 762, 10, OUT)
    # rug
    c.se(512, 858, 348, 74, TEAL, ow=10)
    c.ellipse(512, 858, 265, 46, (39, 138, 133))
    c.ellipse(512, 858, 220, 34, YELLOW)
    for i in range(12):
        a = i * math.pi / 6 + 0.2
        c.circle(512 + math.cos(a) * 300, 858 + math.sin(a) * 56, 8, YELLOW)


def draw_bunting(c):
    def ycurve(x):
        return 48 + 66 * (1 - ((x - 512) / 512) ** 2)

    cols = [RED, TEAL, YELLOW]
    for i, x in enumerate(range(84, 1000, 104)):
        y0 = ycurve(x - 45); y1 = ycurve(x + 45)
        pts = [(x - 45, y0), (x + 45, y1), (x + 4, (y0 + y1) / 2 + 82)]
        c.sp(pts, cols[i % 3], ow=5)
    curve = [(x, ycurve(x)) for x in range(0, 1025, 32)]
    c.stroke(curve, 8, OUT)


def draw_balloon(c, cx, cy, rx, ry, col, ax, ay):
    pts = [(cx + (ax - cx) * t, cy + ry + (ay - cy - ry) * t + math.sin(t * math.pi) * 14)
           for t in [0, 0.25, 0.5, 0.75, 1]]
    c.stroke(pts, 5, OUT)
    c.sp([(cx, cy + ry - 1), (cx - 11, cy + ry + 13), (cx + 11, cy + ry + 13)], col, ow=4)
    c.se(cx, cy, rx, ry, col, ow=8)
    c.ellipse(cx - rx * 0.35, cy - ry * 0.38, rx * 0.2, ry * 0.28, (255, 245, 220))


def balloons(c):
    draw_balloon(c, 94, 184, 54, 66, RED, 112, 372)
    draw_balloon(c, 170, 142, 50, 62, TEAL, 118, 372)
    draw_balloon(c, 46, 292, 44, 56, YELLOW, 104, 380)
    draw_balloon(c, 930, 184, 54, 66, RED, 912, 372)
    draw_balloon(c, 854, 142, 50, 62, TEAL, 906, 372)
    draw_balloon(c, 978, 292, 44, 56, YELLOW, 920, 380)


def draw_chair(c):
    # feet
    c.sr(320, 698, 382, 792, 12, (98, 62, 40), ow=6)
    c.sr(642, 698, 704, 792, 12, (98, 62, 40), ow=6)
    # armchair back
    c.sr(326, 246, 698, 664, 78, RED, ow=10)
    c.rrect(354, 282, 670, 622, 58, (180, 43, 47))
    c.rrect(372, 300, 652, 330, 14, (206, 62, 56))
    # seat cushion
    c.sr(294, 604, 730, 728, 48, (228, 77, 64), ow=10)
    # rolled arms
    c.sr(262, 456, 376, 742, 50, RED, ow=10)
    c.sr(648, 456, 762, 742, 50, RED, ow=10)
    c.ellipse(319, 500, 36, 26, (233, 86, 68))
    c.ellipse(705, 500, 36, 26, (233, 86, 68))


def draw_grandpa(c):
    # cardigan torso
    c.sr(392, 432, 632, 704, 86, GREEN, ow=10)
    c.ellipse(512, 608, 106, 78, (124, 166, 129))
    c.sp([(470, 444), (512, 516), (554, 444)], WHITE, ow=6)
    c.circle(512, 556, 9, OUT); c.circle(512, 600, 9, OUT); c.circle(512, 644, 9, OUT)
    # sleeves
    for arm in ([(414, 486), (388, 570), (456, 592)], [(610, 486), (636, 570), (568, 592)]):
        c.stroke(arm, 56, OUT); c.stroke(arm, 38, GREEN)
    # pyjama legs and slippers
    for leg in ([(466, 676), (448, 760)], [(558, 676), (578, 760)]):
        c.stroke(leg, 66, OUT); c.stroke(leg, 48, (109, 82, 66))
    for sx in (426, 598):
        c.se(sx, 792, 62, 28, (146, 60, 68), ow=8)
        c.se(sx + (26 if sx < 500 else -26), 768, 28, 15, WHITE, ow=6)
    c.stroke([(400, 792), (452, 792)], 6, OUT)
    c.stroke([(572, 792), (624, 792)], 6, OUT)
    # neck, ears, head
    c.sr(486, 408, 538, 452, 12, SKIN, ow=7)
    c.se(422, 356, 18, 24, SKIN, ow=7)
    c.se(602, 356, 18, 24, SKIN, ow=7)
    c.se(512, 342, 90, 96, SKIN, ow=10)
    # white side hair
    c.se(430, 328, 24, 30, WHITE, ow=7)
    c.se(436, 364, 20, 24, WHITE, ow=7)
    c.se(594, 328, 24, 30, WHITE, ow=7)
    c.se(588, 364, 20, 24, WHITE, ow=7)
    # eyebrows and serene closed eyes
    for pts in ([(456, 336), (478, 328), (498, 335)], [(526, 335), (546, 328), (568, 336)]):
        c.stroke(pts, 18, WHITE); c.stroke(pts, 9, OUT)
    for pts in ([(466, 350), (478, 358), (490, 350)], [(534, 350), (546, 358), (558, 350)]):
        c.stroke(pts, 6, OUT)
    # slipped glasses
    c.line(452, 378, 434, 360, 7, OUT)
    c.line(572, 378, 590, 360, 7, OUT)
    c.se(476, 384, 25, 25, (224, 244, 241), ow=7)
    c.se(548, 384, 25, 25, (224, 244, 241), ow=7)
    c.line(501, 382, 523, 382, 8, OUT)
    # nose
    c.se(512, 393, 21, 18, (232, 158, 116), ow=7)
    # white mustache
    c.se(512, 421, 20, 15, WHITE, ow=7)
    c.se(487, 425, 30, 19, WHITE, ow=7)
    c.se(537, 425, 30, 19, WHITE, ow=7)
    # open snoring mouth
    c.se(512, 456, 20, 18, (108, 35, 38), ow=7)
    c.ellipse(512, 463, 11, 7, PINK)
    c.ellipse(512, 443, 12, 5, (150, 60, 60))
    # tilted party hat
    c.sp([(594, 176), (446, 262), (552, 292)], YELLOW, ow=9)
    for x, y, r, col in [(548, 232, 10, TEAL), (522, 254, 9, RED), (570, 262, 8, TEAL),
                         (492, 262, 7, TEAL), (535, 278, 7, RED)]:
        c.circle(x, y, r, col)
    c.se(600, 166, 22, 22, WHITE, ow=7)
    # hands folded on belly
    for hx in (462, 562):
        c.se(hx, 594, 32, 27, SKIN, ow=8)
        for dx in (-12, 0, 12):
            c.line(hx + dx, 579, hx + dx, 595, 5, OUT)


def draw_zzz(c):
    for px, py, w, h, sw in [(628, 224, 42, 38, 14), (686, 170, 54, 48, 18), (752, 104, 68, 58, 22)]:
        pts = [(px, py), (px + w, py), (px, py + h), (px + w, py + h)]
        c.stroke(pts, sw + 12, CREAM)
        c.stroke(pts, sw, (34, 54, 78))


def draw_woman(c):
    # tiptoe legs
    for leg in ([(126, 676), (110, 818)], [(156, 676), (168, 810)]):
        c.stroke(leg, 30, OUT); c.stroke(leg, 17, SKIN)
    c.se(128, 840, 42, 14, (86, 48, 58), ow=7)
    c.se(184, 834, 42, 14, (86, 48, 58), ow=7)
    c.poly([(98, 836), (92, 850), (112, 848)], (86, 48, 58))
    c.poly([(154, 830), (148, 844), (168, 842)], (86, 48, 58))
    # dress, leaning toward Grandpa and the cake
    c.sp([(118, 444), (188, 444), (198, 690), (78, 690)], PURPLE, ow=9)
    c.line(88, 668, 190, 668, 9, PINK)
    c.circle(150, 470, 8, YELLOW); c.circle(152, 498, 8, YELLOW)
    # hair bun and face
    c.se(110, 342, 28, 26, (112, 68, 44), ow=8)
    c.se(150, 366, 52, 46, (112, 68, 44), ow=9)
    c.se(160, 386, 42, 44, SKIN, ow=8)
    c.se(200, 392, 10, 9, SKIN, ow=5)
    # party hat
    c.sp([(134, 282), (110, 344), (186, 332)], TEAL, ow=8)
    c.circle(140, 314, 8, YELLOW); c.circle(160, 326, 7, YELLOW)
    c.se(134, 278, 14, 14, YELLOW, ow=6)
    # wide eyes, raised brows, wide open shouting mouth
    for ex, ey, er in ((170, 374, 13), (192, 374, 11)):
        c.se(ex, ey, er, er + 2, WHITE, ow=5)
        c.circle(ex + 4, ey + 2, 5, OUT)
    c.stroke([(160, 356), (172, 350), (182, 354)], 6, OUT)
    c.stroke([(189, 353), (197, 351), (203, 355)], 6, OUT)
    c.se(190, 409, 13, 15, (92, 38, 44), ow=5)
    c.ellipse(190, 418, 8, 6, PINK)
    c.ellipse(162, 402, 10, 6, PINK)
    # far sleeve reaching behind the cake
    arm_far = [(188, 466), (255, 540), (330, 606)]
    c.stroke(arm_far, 40, OUT); c.stroke(arm_far, 24, PURPLE)
    # big two-layer cake, carried toward Grandpa
    c.se(242, 618, 106, 14, (236, 228, 214), ow=7)
    c.sr(160, 538, 324, 616, 12, (244, 154, 170), ow=8)
    c.sr(182, 486, 302, 544, 12, (253, 224, 146), ow=8)
    for x, y, r, col in [(190, 590, 8, WHITE), (226, 590, 8, WHITE), (262, 590, 8, WHITE),
                         (298, 590, 8, WHITE), (200, 560, 7, YELLOW), (242, 560, 7, YELLOW),
                         (284, 560, 7, YELLOW), (208, 512, 7, TEAL), (242, 512, 7, TEAL),
                         (276, 512, 7, TEAL)]:
        c.circle(x, y, r, col)
    candle_cols = [TEAL, RED, PURPLE, PINK, TEAL]
    for i, x in enumerate((200, 221, 242, 263, 284)):
        c.sr(x - 6, 450, x + 6, 492, 4, candle_cols[i], ow=4)
        c.se(x, 438, 7, 12, YELLOW, ow=4)
        c.ellipse(x, 442, 3, 6, (240, 130, 50))
    # near sleeve and hands holding platter
    arm_near = [(124, 462), (96, 556), (144, 612)]
    c.stroke(arm_near, 40, OUT); c.stroke(arm_near, 24, PURPLE)
    c.se(156, 616, 18, 16, SKIN, ow=7)
    c.se(332, 612, 18, 16, SKIN, ow=7)
    for dy in (-6, 4):
        c.line(140, 614 + dy, 154, 616 + dy, 4, OUT)
        c.line(336, 610 + dy, 350, 608 + dy, 4, OUT)


def draw_man(c):
    # legs and shoes
    for leg in ([(848, 620), (838, 820)], [(886, 620), (902, 820)]):
        c.stroke(leg, 64, OUT); c.stroke(leg, 46, (66, 62, 92))
    c.se(832, 843, 48, 18, (70, 44, 42), ow=7)
    c.se(908, 843, 50, 18, (70, 44, 42), ow=7)
    # sweater torso
    c.sr(802, 438, 920, 642, 60, BLUE, ow=10)
    c.rrect(814, 556, 908, 574, 8, YELLOW)
    # raised throwing arm
    arm_up = [(900, 468), (950, 394), (922, 326)]
    c.stroke(arm_up, 52, OUT); c.stroke(arm_up, 36, BLUE)
    c.se(918, 314, 25, 27, (226, 164, 120), ow=7)
    for dx, dy in ((-16, -22), (-4, -28), (9, -27), (19, -20)):
        c.line(916 + dx * 0.4, 308 + dy * 0.4, 916 + dx, 308 + dy, 13, OUT)
        c.line(916 + dx * 0.4, 308 + dy * 0.4, 916 + dx, 308 + dy, 7, (226, 164, 120))
    # hair, face, ear
    c.se(866, 386, 52, 48, (74, 48, 38), ow=8)
    c.se(852, 398, 44, 46, (226, 164, 120), ow=8)
    c.circle(902, 400, 13, (226, 164, 120))
    c.circle(902, 400, 13, (226, 164, 120)); c.ellipse(902, 400, 13, 13, (226, 164, 120))
    # wide eyes looking at grandpa
    for ex, ey, er in ((828, 388, 13), (854, 388, 13)):
        c.se(ex, ey, er, er + 2, WHITE, ow=5)
        c.circle(ex - 4, ey + 1, 5.5, OUT)
    c.stroke([(816, 365), (828, 358), (839, 365)], 7, OUT)
    c.stroke([(848, 362), (860, 357), (872, 363)], 7, OUT)
    c.se(814, 404, 10, 9, (226, 164, 120), ow=5)
    # mouth and vertical index finger pressed on lips ("shh")
    c.se(828, 427, 13, 10, (92, 38, 44), ow=5)
    c.ellipse(828, 432, 8, 4, PINK)
    arm_mouth = [(808, 474), (782, 534), (806, 464)]
    c.stroke(arm_mouth, 46, OUT); c.stroke(arm_mouth, 32, BLUE)
    c.se(806, 464, 25, 23, (226, 164, 120), ow=7)
    c.stroke([(796, 456), (806, 464), (798, 472)], 5, OUT)
    c.stroke([(812, 455), (820, 464), (814, 474)], 5, OUT)
    c.se(830, 456, 11, 9, (226, 164, 120), ow=5)
    c.stroke([(820, 452), (828, 416), (829, 400)], 21, OUT)
    c.stroke([(820, 452), (828, 416), (829, 400)], 11, (226, 164, 120))
    c.se(829, 398, 9, 11, (226, 164, 120), ow=5)
    # red party hat
    c.sp([(890, 286), (838, 346), (926, 336)], RED, ow=9)
    c.circle(886, 316, 9, YELLOW); c.circle(870, 332, 7, YELLOW)
    c.se(892, 278, 20, 20, WHITE, ow=7)


def draw_confetti(c):
    bits = [(768, 286, RED), (806, 248, TEAL), (738, 342, PURPLE),
            (760, 376, RED), (862, 260, PINK), (886, 244, TEAL),
            (756, 472, TEAL), (782, 524, RED), (956, 452, TEAL),
            (958, 488, PURPLE), (904, 560, RED), (846, 588, TEAL),
            (762, 592, YELLOW), (978, 412, PINK), (934, 542, YELLOW),
            (724, 296, YELLOW), (748, 406, RED), (966, 350, YELLOW),
            (888, 604, PINK), (804, 630, RED)]
    for i, (x, y, col) in enumerate(bits):
        if i % 3 == 0:
            r = 10
            c.poly([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], col)
            c.stroke([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], 4, OUT, closed=True)
        else:
            c.se(x, y, 9, 9, col, ow=4)


def render():
    c = Canvas(1024, 1024, 2)
    draw_background(c)
    draw_bunting(c)
    balloons(c)
    draw_chair(c)
    draw_grandpa(c)
    draw_zzz(c)
    draw_woman(c)
    draw_man(c)
    draw_confetti(c)
    return c.downsample()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else (
        os.environ.get("GRANDPA_OUTPUT") or os.environ.get("OUTPUT") or "/output/entry.png")
    rgb = render()
    n = write_png(out, 1024, 1024, rgb)
    print(f"wrote {out} ({n} bytes)")


if __name__ == "__main__":
    main()

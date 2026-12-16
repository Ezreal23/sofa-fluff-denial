#!/usr/bin/env python3
"""Sofa Fluff Denial — original editorial-cartoon scene, stdlib only.

Draws a 1024x1024 PNG: a golden retriever sitting proudly amid exploded
sofa-cushion fluff, pretending it never touched the cushion.
Rendered at 2x and box-downscaled for anti-aliasing. Deterministic.
"""
import math
import os
import random
import struct
import zlib

SS = 2                      # supersampling factor
W = H = 1024
CW, CH = W * SS, H * SS

# ---------- palette ----------
INK      = (59, 42, 32)     # warm dark-brown outline
WALL     = (246, 231, 203)
WALL_LO  = (238, 214, 175)
FLOOR    = (176, 124, 78)
FLOOR_D  = (148, 100, 60)
RUG      = (64, 128, 128)
RUG_D    = (47, 102, 104)
RUG_RING = (222, 164, 92)
SOFA     = (94, 130, 160)   # dusty blue sofa
SOFA_D   = (70, 102, 130)
SOFA_L   = (118, 154, 182)
HOLE     = (44, 34, 30)
FLUFF    = (255, 251, 240)
FLUFF_S  = (232, 222, 200)  # fluff shadow
GOLD     = (224, 164, 72)   # retriever coat
GOLD_D   = (196, 132, 48)
GOLD_DD  = (164, 104, 36)
CREAM    = (250, 230, 190)
NOSE     = (48, 36, 34)
PINK     = (232, 140, 140)
LAMP     = (240, 196, 96)
LEAF     = (96, 150, 92)
RED      = (200, 84, 72)
WHITE    = (255, 255, 255)


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= CH:
            return
        x0 = max(0, x0); x1 = min(CW - 1, x1)
        if x1 < x0:
            return
        i = (y * CW + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        x, y, w, h = int(x * SS), int(y * SS), int(w * SS), int(h * SS)
        for yy in range(y, y + h):
            self._span(yy, x, x + w - 1, color)

    def rrect(self, x, y, w, h, r, color):
        x, y, w, h, r = x * SS, y * SS, w * SS, h * SS, r * SS
        for yy in range(int(y), int(y + h)):
            dy = 0
            if yy < y + r:
                dy = (y + r) - yy
            elif yy > y + h - r:
                dy = yy - (y + h - r)
            inset = 0
            if dy:
                inset = r - math.sqrt(max(0.0, r * r - dy * dy))
            self._span(yy, int(x + inset), int(x + w - inset) - 1, color)

    def rrect_o(self, x, y, w, h, r, color, ow=5):
        self.rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, INK)
        self.rrect(x, y, w, h, r, color)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rot == 0.0:
            for yy in range(int(cy - ry), int(cy + ry) + 1):
                t = (yy - cy) / ry
                if abs(t) > 1:
                    continue
                dx = rx * math.sqrt(1 - t * t)
                self._span(yy, int(cx - dx), int(cx + dx), color)
            return
        cr, sr = math.cos(rot), math.sin(rot)
        ext = math.sqrt(rx * rx + ry * ry)
        for yy in range(int(cy - ext), int(cy + ext) + 1):
            if yy < 0 or yy >= CH:
                continue
            run = None
            for xx in range(int(cx - ext), int(cx + ext) + 1):
                dx, dy = xx - cx, yy - cy
                u = (dx * cr + dy * sr) / rx
                v = (-dx * sr + dy * cr) / ry
                inside = u * u + v * v <= 1.0
                if inside and run is None:
                    run = xx
                elif not inside and run is not None:
                    self._span(yy, run, xx - 1, color)
                    run = None
            if run is not None:
                self._span(yy, run, int(cx + ext), color)

    def ellipse_o(self, cx, cy, rx, ry, color, ow=5, rot=0.0):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
        self.ellipse(cx, cy, rx, ry, color, rot)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def circle_o(self, cx, cy, r, color, ow=4):
        self.ellipse_o(cx, cy, r, r, color, ow)

    def poly(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) / (y2 - y1) * (x2 - x1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, int(nodes[i]), int(nodes[i + 1]), color)

    def poly_o(self, pts, color, ow=5):
        self.poly(pts, color)
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            self.line(x1, y1, x2, y2, ow, INK)

    def line(self, x1, y1, x2, y2, width, color):
        x1, y1, x2, y2 = x1 * SS, y1 * SS, x2 * SS, y2 * SS
        w = width * SS / 2
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy or 1
        for yy in range(int(min(y1, y2) - w - 1), int(max(y1, y2) + w + 2)):
            if yy < 0 or yy >= CH:
                continue
            run = None
            for xx in range(int(min(x1, x2) - w - 1), int(max(x1, x2) + w + 2)):
                t = max(0.0, min(1.0, ((xx - x1) * dx + (yy - y1) * dy) / length2))
                px_, py_ = x1 + t * dx, y1 + t * dy
                inside = (xx - px_) ** 2 + (yy - py_) ** 2 <= w * w
                if inside and run is None:
                    run = xx
                elif not inside and run is not None:
                    self._span(yy, run, xx - 1, color)
                    run = None
            if run is not None:
                self._span(yy, run, int(max(x1, x2) + w + 1), color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p


def fluff_cloud(c, cx, cy, scale, rng, puffs=9):
    """Cluster of overlapping cream puffs with a soft shadow layer."""
    blobs = []
    for _ in range(puffs):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, 0.75) * scale
        blobs.append((cx + d * math.cos(a), cy + d * math.sin(a) * 0.72,
                      rng.uniform(0.34, 0.58) * scale))
    blobs.append((cx, cy, 0.62 * scale))
    for x, y, r in blobs:                      # shadow / outline layer
        c.circle(x, y + r * 0.16, r, FLUFF_S)
    for x, y, r in blobs:
        c.circle(x, y, r, FLUFF)
    for x, y, r in blobs[:3]:                  # soft underside shading only
        c.arc(x, y - r * 0.15, r * 0.7, r * 0.62, 0.5, 2.6, 4, FLUFF_S)


def draw():
    c = Canvas()
    rng = random.Random(20261216)

    # ----- room -----
    c.rect(0, 0, W, 700, WALL)
    c.rect(0, 640, W, 70, WALL_LO)                       # skirting band
    c.rect(0, 700, W, 324, FLOOR)
    for i in range(9):                                   # floorboards
        y = 712 + i * 38
        c.line(0, y, W, y, 3, FLOOR_D)
    for i in range(9):                                   # staggered plank joints
        y = 712 + i * 38
        for j in range(3):
            x = ((i * 173 + j * 341) % 980) + 20
            c.line(x, y, x, y + 38, 3, FLOOR_D)
    c.line(0, 700, W, 700, 6, INK)

    # window, left
    c.rrect_o(64, 84, 216, 300, 14, (196, 228, 240), 6)
    c.line(172, 84, 172, 384, 8, INK)
    c.line(64, 234, 280, 234, 8, INK)
    c.circle(118, 150, 30, LAMP)                         # sun
    c.ellipse(222, 160, 44, 20, WHITE)
    c.ellipse(196, 176, 34, 16, WHITE)
    c.poly_o([(64, 84), (112, 84), (96, 384), (64, 384)], RED, 4)   # curtains
    c.poly_o([(280, 84), (232, 84), (248, 384), (280, 384)], RED, 4)

    # crooked picture frame, right (knocked askew by the chaos)
    c.poly_o([(756, 118), (944, 92), (960, 252), (772, 278)], (150, 104, 62), 5)
    c.poly([(776, 136), (926, 114), (938, 236), (788, 258)], (214, 236, 220))
    c.circle(856, 172, 30, LAMP)
    c.poly([(788, 258), (850, 196), (896, 258)], LEAF)
    c.poly([(852, 258), (906, 206), (938, 236), (938, 258)], (74, 124, 74))

    # floor lamp, far right, clear of the sofa arm
    c.line(966, 430, 966, 792, 9, INK)
    c.ellipse_o(966, 802, 44, 13, INK, 2)
    c.poly_o([(942, 332), (990, 332), (1012, 436), (920, 436)], LAMP, 5)
    c.ellipse(966, 436, 34, 8, (255, 226, 150))

    # rug
    c.ellipse_o(512, 872, 430, 128, RUG, 6)
    c.ellipse(512, 872, 372, 104, RUG_D)
    c.ellipse(512, 872, 300, 80, RUG)
    c.ellipse(512, 872, 300, 80, RUG)
    for a in range(0, 360, 30):
        x = 512 + 336 * math.cos(math.radians(a))
        y = 872 + 92 * math.sin(math.radians(a))
        c.circle(x, y, 9, RUG_RING)

    # ----- sofa: wide, so the crime scene shows beside the dog -----
    c.rrect_o(128, 356, 768, 268, 48, SOFA, 6)           # backrest
    c.rrect_o(164, 386, 322, 196, 36, SOFA_L, 3)         # back cushions
    c.rrect_o(512, 386, 348, 196, 36, SOFA_L, 3)
    c.line(500, 390, 500, 578, 5, SOFA_D)
    for bx, by in [(250, 470), (400, 470), (600, 470), (780, 470)]:
        c.circle(bx, by, 7, SOFA_D)                      # tufting buttons
    # intact left seat cushion
    c.rrect_o(164, 582, 330, 104, 28, SOFA_L, 5)
    # ripped-open right seat cushion — the visible crime scene
    c.rrect_o(514, 582, 346, 104, 28, SOFA, 5)
    c.poly_o([(610, 606), (700, 588), (792, 602), (840, 632),
              (806, 670), (690, 682), (616, 660)], HOLE, 5)
    # torn fabric flap peeled back and hanging out
    c.poly_o([(792, 626), (884, 706), (820, 756), (748, 672)], SOFA_D, 5)
    c.poly([(792, 626), (848, 688), (792, 706)], SOFA_L)
    c.line(792, 626, 820, 756, 4, INK)
    # arms
    c.rrect_o(84, 486, 112, 256, 44, SOFA_D, 6)
    c.rrect_o(828, 486, 112, 256, 44, SOFA_D, 6)
    c.ellipse(140, 512, 40, 21, SOFA)
    c.ellipse(884, 512, 40, 21, SOFA)
    c.rect(128, 714, 768, 36, SOFA_D)                    # base shadow band
    c.line(128, 714, 896, 714, 5, INK)
    for x in (176, 812):                                 # stubby legs
        c.rrect_o(x, 746, 36, 46, 8, (110, 76, 48), 4)

    # fluff bursting from the hole + airborne clouds (hole stays visible)
    fluff_cloud(c, 706, 552, 76, rng, 12)
    fluff_cloud(c, 624, 500, 54, rng)
    fluff_cloud(c, 820, 486, 62, rng)
    fluff_cloud(c, 716, 388, 54, rng)
    fluff_cloud(c, 872, 612, 46, rng)
    fluff_cloud(c, 140, 624, 46, rng)
    fluff_cloud(c, 250, 470, 40, rng)
    for _ in range(40):                                  # drifting bits
        x, y = rng.uniform(90, 950), rng.uniform(280, 690)
        fluff_cloud(c, x, y, rng.uniform(9, 22), rng, 5)
    # redraw the wound over the fluff: jagged torn hole + peeled fabric tongue
    c.poly_o([(640, 630), (676, 606), (706, 626), (742, 604), (776, 628),
              (812, 618), (838, 646), (800, 660), (822, 682), (756, 690),
              (724, 668), (686, 688), (652, 662)], HOLE, 5)
    fluff_cloud(c, 716, 632, 42, rng, 8)                 # stuffing spilling out
    c.poly_o([(776, 648), (846, 682), (834, 744), (786, 722),
              (758, 682)], SOFA_D, 5)
    c.poly([(776, 648), (822, 682), (788, 706)], SOFA_L)
    for t in (0.25, 0.5, 0.75):                          # stitch dashes on flap
        x = 776 + (834 - 776) * t
        y = 648 + (744 - 648) * t
        c.line(x - 8, y, x + 8, y + 6, 4, CREAM)

    # ----- golden retriever, sitting proudly, denying everything -----
    # feathered tail curled around the left side, tip cream
    c.ellipse_o(252, 892, 122, 42, GOLD_D, 5, rot=0.32)
    c.ellipse(258, 884, 96, 28, GOLD, rot=0.32)
    c.ellipse(168, 916, 40, 20, CREAM, rot=0.32)
    for i in range(4):
        c.arc(222 + i * 30, 878 + i * 5, 20, 11, 0.3, 2.7, 4, GOLD_DD)
    # haunches
    c.ellipse_o(340, 842, 94, 102, GOLD, 6, rot=0.25)
    c.ellipse_o(572, 842, 94, 102, GOLD, 6, rot=-0.25)
    # body, chest out, shifted left so the torn cushion stays visible
    c.ellipse_o(456, 742, 136, 166, GOLD, 6)
    c.ellipse(456, 766, 90, 130, CREAM)                  # cream chest
    for i in range(3):                                   # soft chest feathering
        y = 712 + i * 52
        c.line(408, y, 456, y + 26, 4, GOLD)
        c.line(504, y, 456, y + 26, 4, GOLD)
    # planted front leg (left) + paw
    c.rrect_o(368, 762, 52, 146, 24, GOLD, 5)
    c.ellipse_o(394, 918, 46, 26, GOLD, 5)
    c.line(380, 900, 380, 926, 4, GOLD_DD)
    c.line(406, 900, 406, 926, 4, GOLD_DD)
    # raised paw, swearing innocence — clear of the ear, pad facing us
    c.line(548, 706, 648, 580, 58, INK)
    c.line(548, 706, 648, 580, 46, GOLD)
    c.ellipse_o(664, 552, 46, 56, GOLD, 5, rot=-0.25)
    for dx, dy in ((-28, -40), (0, -52), (28, -40)):    # toe beans
        c.circle_o(664 + dx, 552 + dy, 14, PINK, 3)
    c.ellipse_o(664, 566, 21, 16, PINK, 3)               # main pad
    # hind paws peeking out
    c.ellipse_o(304, 932, 54, 27, GOLD, 5)
    c.ellipse_o(608, 932, 54, 27, GOLD, 5)

    # ears first (behind head): long, floppy, darker gold
    c.ellipse_o(334, 514, 56, 122, GOLD_D, 6, rot=0.28)
    c.ellipse_o(578, 514, 56, 122, GOLD_D, 6, rot=-0.28)
    c.ellipse(340, 532, 34, 92, GOLD_DD, rot=0.28)
    c.ellipse(572, 532, 34, 92, GOLD_DD, rot=-0.28)
    # head, chin up
    c.ellipse_o(456, 476, 132, 118, GOLD, 6)
    c.ellipse(456, 430, 96, 62, (236, 188, 102))         # forehead light
    # muzzle
    c.ellipse_o(456, 542, 74, 56, CREAM, 5)
    c.ellipse_o(456, 514, 34, 24, NOSE, 3)
    c.ellipse(444, 506, 11, 7, (120, 104, 100))          # nose shine
    c.line(456, 538, 456, 554, 5, INK)
    # guilty lopsided grin, tongue tip peeking out one side
    c.arc(456, 540, 46, 30, 0.25, math.pi * 0.72, 6, INK)
    c.ellipse_o(492, 574, 15, 20, PINK, 3, rot=0.3)
    c.ellipse(412, 558, 18, 11, PINK)                    # blush of guilt
    c.ellipse(502, 554, 18, 11, PINK)
    # eyes glancing hard sideways, away from the crime scene
    for ex in (398, 514):
        c.ellipse_o(ex, 464, 27, 31, WHITE, 4)
        c.circle(ex - 13, 456, 13, NOSE)                 # pupils glance left/up
        c.circle(ex - 17, 450, 4.5, WHITE)
    # raised eyebrows, one higher than the other
    c.arc(398, 420, 32, 16, math.pi * 1.12, math.pi * 1.88, 7, GOLD_DD)
    c.arc(514, 428, 32, 16, math.pi * 1.12, math.pi * 1.88, 7, GOLD_DD)
    # collar with tag
    c.arc(456, 580, 104, 62, 0.35, math.pi - 0.35, 20, RED)
    c.circle_o(456, 648, 17, LAMP, 4)
    c.circle(456, 648, 6, (196, 148, 52))
    # tilted halo of innocence + one guilty sweat drop
    c.arc(408, 330, 74, 20, 0, math.tau, 10, (232, 176, 64))
    c.arc(408, 330, 74, 20, 0, math.tau, 4, (250, 222, 140))
    c.poly([(612, 396), (632, 436), (592, 436)], (140, 200, 232))
    c.circle(612, 436, 20, (140, 200, 232))
    c.circle(604, 430, 6, WHITE)

    # fluff ON the culprit: head tuft, ear, nose, chest, raised paw
    fluff_cloud(c, 508, 368, 36, rng, 7)
    fluff_cloud(c, 340, 430, 28, rng, 6)
    fluff_cloud(c, 494, 502, 19, rng, 5)                 # on the nose
    fluff_cloud(c, 398, 812, 26, rng, 6)
    fluff_cloud(c, 622, 636, 24, rng, 6)                 # stuck to raised leg

    # ----- floor fluff, paw-print trail, chewed toy -----
    for x, y, s in [(250, 800, 54), (800, 820, 60), (170, 900, 44),
                    (880, 930, 50), (330, 700, 40), (730, 730, 42),
                    (512, 972, 56), (120, 770, 36), (920, 760, 38)]:
        fluff_cloud(c, x, y, s, rng, 8)
    # paw prints trailing from the ripped cushion straight to the dog
    for x, y in [(806, 782), (740, 822), (678, 862)]:
        c.ellipse(x, y, 18, 14, FLUFF_S)
        for dx in (-17, 0, 17):
            c.circle(x + dx, y - 19, 7.5, FLUFF_S)
    # chewed bone toy, incriminating evidence
    c.line(196, 958, 272, 918, 30, INK)
    c.line(196, 958, 272, 918, 20, CREAM)
    for x, y in [(188, 946), (204, 970), (264, 906), (282, 930)]:
        c.circle_o(x, y, 17, CREAM, 4)
    c.line(224, 944, 244, 932, 12, RED)

    return c


def downscale(c):
    """Box-downscale the 2x canvas to 1024x1024 RGB bytes."""
    out = bytearray(W * H * 3)
    src = c.px
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j]     = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downscale(draw()))


if __name__ == "__main__":
    main()

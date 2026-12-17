#!/usr/bin/env python3
"""Draw "Brewed to Perfection: A Sleepy Owl Barista's First Latte Art".

A tiny, drowsy owl barista in a teal apron pours steamed milk from a
steel pitcher into a big coral mug, revealing a hilariously crooked
cream heart on the coffee. Cozy storybook style, thick brown outlines,
warm morning cafe: round window with sun rays, hanging lamp, bunting,
wooden counter, floating Zzz and a hand-lettered sign.

Pure Python standard library: a small scanline rasterizer renders the
scene at 2048x2048, box-downscales it to 1024x1024 for smooth edges,
and encodes the PNG by hand (zlib + struct). No network, no randomness,
fully deterministic. Run with: python3 main.py
"""

import math
import os
import struct
import zlib

S = 2                # render scale: scene is designed at 1024, drawn at 2048
W = 1024 * S         # canvas edge in device pixels
OUT = 1024           # final image edge

# ---------------------------------------------------------------- palette
INK = (74, 44, 32)          # dark brown outlines
CREAM = (255, 243, 218)
PAPER = (255, 248, 236)
OWL = (146, 96, 62)         # warm brown feathers
OWL_DARK = (112, 70, 44)
OWL_TAN = (217, 160, 102)
BELLY = (255, 236, 205)
TEAL = (38, 132, 128)       # apron
TEAL_DARK = (27, 99, 97)
CORAL = (221, 107, 77)      # mug
CORAL_LIGHT = (239, 140, 106)
COFFEE = (107, 58, 34)
STEEL = (207, 216, 220)
STEEL_DARK = (158, 175, 184)
ORANGE = (240, 140, 46)
PINK = (244, 164, 164)
YELLOW = (250, 199, 84)
PURPLE = (122, 90, 160)
WHITE = (255, 255, 255)
BLACK = (38, 26, 22)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    """RGB rasterizer: every primitive funnels through span()."""

    def __init__(self):
        self.buf = bytearray(W * W * 3)
        self.clip = None  # (cx, cy, rx, ry) in design coords, or None

    # -- core ----------------------------------------------------------
    def span(self, y, x0, x1, col):
        """Fill device row y from device x0..x1 inclusive."""
        if y < 0 or y >= W:
            return
        if self.clip is not None:
            cx, cy, rx, ry = (v * S for v in self.clip)
            dy = (y + 0.5 - cy) / ry
            if abs(dy) >= 1.0:
                return
            half = rx * math.sqrt(1.0 - dy * dy)
            x0 = max(x0, math.ceil(cx - half))
            x1 = min(x1, math.floor(cx + half))
        x0 = max(x0, 0)
        x1 = min(x1, W - 1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    # -- shapes (design coords, 1024 space) ----------------------------
    def rect(self, x0, y0, x1, y1, col):
        for y in range(round(y0 * S), round(y1 * S)):
            self.span(y, round(x0 * S), round(x1 * S) - 1, col)

    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        """Filled ellipse, optionally rotated by rot degrees."""
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        ex = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2)
        ey = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
        for yy in range(math.floor((cy - ey) * S), math.ceil((cy + ey) * S)):
            dy = (yy + 0.5) / S - cy
            # Solve ((dx*ca+dy*sa)/rx)^2 + ((-dx*sa+dy*ca)/ry)^2 <= 1 for dx
            qa = (ca / rx) ** 2 + (sa / ry) ** 2
            qb = 2.0 * dy * sa * ca * (1.0 / rx ** 2 - 1.0 / ry ** 2)
            qc = (dy * sa / rx) ** 2 + (dy * ca / ry) ** 2 - 1.0
            disc = qb * qb - 4.0 * qa * qc
            if disc < 0:
                continue
            root = math.sqrt(disc)
            lo = cx + (-qb - root) / (2.0 * qa)
            hi = cx + (-qb + root) / (2.0 * qa)
            self.span(yy, math.ceil(lo * S), math.floor(hi * S), col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        """Filled polygon via scanline edge intersections."""
        ys = [p[1] for p in pts]
        for yy in range(math.floor(min(ys) * S), math.ceil(max(ys) * S)):
            y = (yy + 0.5) / S
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, math.ceil(xs[i] * S), math.floor(xs[i + 1] * S), col)

    def rrect(self, x0, y0, x1, y1, r, col):
        self.rect(x0 + r, y0, x1 - r, y1, col)
        self.rect(x0, y0 + r, x1, y1 - r, col)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, col)

    # -- strokes (stamped circles along a path) ------------------------
    def stamp_path(self, pts, width, col):
        r = width / 2.0
        for x, y in pts:
            self.circle(x, y, r, col)

    def line(self, p1, p2, width, col):
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / max(1.0, width * 0.35)))
        self.stamp_path([(p1[0] + (p2[0] - p1[0]) * i / n,
                          p1[1] + (p2[1] - p1[1]) * i / n) for i in range(n + 1)],
                        width, col)

    def polyline(self, pts, width, col, close=False):
        seq = list(pts) + ([pts[0]] if close else [])
        for i in range(len(seq) - 1):
            self.line(seq[i], seq[i + 1], width, col)

    def bezier(self, p0, p1, p2, p3, width, col):
        pts = []
        for i in range(61):
            t = i / 60.0
            u = 1.0 - t
            pts.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] +
                        3 * u * t * t * p2[0] + t ** 3 * p3[0],
                        u ** 3 * p0[1] + 3 * u * u * t * p1[1] +
                        3 * u * t * t * p2[1] + t ** 3 * p3[1]))
        self.stamp_path(pts, width, col)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col):
        n = max(8, int(abs(a1 - a0) * max(rx, ry) / max(1.0, width * 0.35)))
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
                cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
        self.stamp_path(pts, width, col)


# ------------------------------------------------------------ outlined art
def ell_o(c, cx, cy, rx, ry, col, lw=6, rot=0.0, ink=INK):
    c.ellipse(cx, cy, rx + lw / 2, ry + lw / 2, ink, rot)
    c.ellipse(cx, cy, rx, ry, col, rot)


def poly_o(c, pts, col, lw=6, ink=INK):
    c.poly(pts, col)
    c.polyline(pts, lw, ink, close=True)


def rrect_o(c, x0, y0, x1, y1, r, col, lw=6, ink=INK):
    c.rrect(x0 - lw / 2, y0 - lw / 2, x1 + lw / 2, y1 + lw / 2, r + lw / 2, ink)
    c.rrect(x0, y0, x1, y1, r, col)


def heart_pts(cx, cy, size, squash=1.0, tilt=0.0, crooked=False):
    """Parametric heart; crooked=True inflates the left lobe, shrinks
    the right one and leans the whole thing over - the latte-art gag."""
    pts = []
    a = math.radians(tilt)
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3 / 17.0
        y = (13 * math.cos(t) - 5 * math.cos(2 * t) -
             2 * math.cos(3 * t) - math.cos(4 * t)) / 17.0
        if crooked:
            x = x * 1.32 if x < 0 else x * 0.52
            y = y * 1.08 if x < 0 else y * 0.82
        xr = x * math.cos(a) - y * math.sin(a)
        yr = x * math.sin(a) + y * math.cos(a)
        pts.append((cx + xr * size, cy - yr * size * squash))
    return pts


def sparkle(c, cx, cy, r, col=YELLOW):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly_o(c, pts, col, lw=3.5)


# ------------------------------------------------------------- block text
FONT = {
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def draw_text(c, text, cx, cy, scale, col):
    w = len(text) * 6 * scale - scale
    x = cx - w / 2
    y = cy - 3.5 * scale
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            for col_i in range(5):
                if glyph[row][col_i] == "1":
                    c.rect(x + col_i * scale, y + row * scale,
                           x + (col_i + 1) * scale, y + (row + 1) * scale, col)
        x += 6 * scale


# ------------------------------------------------------------------- scene
def draw_scene(c):
    # Warm cream-to-peach wall with faint polka dots.
    top, bottom = (250, 231, 199), (243, 201, 155)
    for y in range(1024):
        c.rect(0, y, 1024, y + 1, lerp(top, bottom, y / 1023))
    for gy in range(40, 760, 92):
        for gx in range(40 + (46 if (gy // 92) % 2 else 0), 1024, 92):
            c.circle(gx, gy, 5, (238, 211, 168))

    # Sun rays spilling from the round window, top-left.
    for ang, length in ((0.15, 430), (0.55, 470), (0.95, 430), (1.3, 360)):
        tip = (205 + length * math.cos(ang), 205 + length * math.sin(ang))
        spread = 0.09
        p1 = (205 + 150 * math.cos(ang - spread), 205 + 150 * math.sin(ang - spread))
        p2 = (205 + 150 * math.cos(ang + spread), 205 + 150 * math.sin(ang + spread))
        c.poly([p1, tip, p2], (252, 226, 170))

    # Round morning window.
    c.circle(205, 205, 152, INK)
    c.clip = (205, 205, 142, 142)
    c.circle(205, 205, 142, (255, 233, 184))
    c.circle(150, 150, 46, YELLOW)                       # sun
    c.circle(150, 150, 34, (255, 219, 110))
    ell_o(c, 268, 168, 44, 20, PAPER, lw=0)              # cloud
    ell_o(c, 240, 180, 34, 16, PAPER, lw=0)
    c.ellipse(120, 372, 170, 86, (150, 190, 130))        # hills
    c.ellipse(310, 386, 170, 92, (122, 172, 112))
    c.line((205, 63), (205, 347), 11, INK)               # muntins
    c.line((63, 205), (347, 205), 11, INK)
    c.clip = None
    c.arc(205, 205, 147, 147, 0, 2 * math.pi, 12, INK)
    rrect_o(c, 92, 338, 318, 362, 10, (169, 116, 79), lw=6)   # sill
    ell_o(c, 300, 330, 20, 14, CORAL, lw=4)              # tiny plant pot
    for dx, dy in ((-14, -22), (0, -30), (14, -22)):
        c.line((300, 322), (300 + dx, 322 + dy), 6, (90, 150, 92))

    # Bunting across the top.
    c.bezier((392, 52), (520, 118), (640, 112), (742, 44), 4, INK)
    flag_cols = [CORAL, TEAL, YELLOW, PINK, TEAL, CORAL]
    for i in range(6):
        t = 0.08 + i * 0.155
        u = 1 - t
        x = u**3*392 + 3*u*u*t*520 + 3*u*t*t*640 + t**3*742
        y = u**3*52 + 3*u*u*t*118 + 3*u*t*t*112 + t**3*44
        poly_o(c, [(x - 24, y + 2), (x + 24, y + 2), (x, y + 52)],
               flag_cols[i], lw=4)

    # Hanging lamp, top-right, with a soft glow.
    for r, col in ((150, (250, 224, 178)), (112, (252, 232, 190)),
                   (78, (254, 240, 206))):
        c.circle(858, 218, r, col)
    c.line((858, 0), (858, 128), 7, INK)
    poly_o(c, [(858, 118), (778, 216), (938, 216)], TEAL, lw=7)
    c.rect(782, 204, 934, 218, TEAL_DARK)
    ell_o(c, 858, 238, 30, 34, (255, 226, 140), lw=6)

    # Wooden counter: top surface, then plank front.
    c.rect(0, 798, 1024, 1024, (169, 116, 79))
    for x in range(0, 1025, 128):
        c.line((x, 806), (x, 1024), 5, (146, 96, 62))
    c.rect(0, 742, 1024, 800, (201, 141, 95))
    c.rect(0, 742, 1024, 756, (219, 164, 116))
    c.line((0, 744), (1024, 744), 7, INK)
    c.line((0, 800), (1024, 800), 7, INK)
    for x in range(70, 1024, 170):                       # wood knots
        c.ellipse(x, 772, 16, 5, (182, 124, 82))

    # Soft shadows on the counter top.
    c.ellipse(360, 776, 190, 24, (182, 124, 82))
    c.ellipse(770, 786, 185, 24, (182, 124, 82))

    draw_owl(c)
    draw_pitcher(c)
    draw_mug(c)

    # Milk stream arcing from the spout into the mug, then the gag.
    c.bezier((756, 444), (778, 530), (724, 606), (742, 652), 19, (185, 205, 212))
    c.bezier((756, 444), (778, 530), (724, 606), (742, 652), 12, WHITE)
    c.ellipse(742, 656, 30, 9, WHITE)
    for dx, dy, r in ((-38, -14, 6), (34, -20, 5), (8, -30, 4)):
        c.circle(742 + dx, 656 + dy, r, WHITE)
    # The gag: one huge lobe, one tiny lobe, leaning hard, clipped to
    # the coffee surface, with the top notch carved back out so the
    # heart reads instantly despite the perspective squash.
    c.clip = (765, 668, 148, 35)
    pts = heart_pts(794, 668, 98, squash=0.43, tilt=-15, crooked=True)
    c.poly(pts, (255, 241, 214))
    c.polyline(pts, 5, (222, 190, 150), close=True)
    c.ellipse(842, 692, 22, 7, (255, 241, 214), rot=24)  # drippy tail
    c.circle(868, 702, 6, (255, 241, 214))
    c.circle(656, 690, 7, (255, 241, 214))               # stray blob
    c.ellipse(788, 636, 17, 11, COFFEE, rot=-15)         # carved notch
    c.clip = None

    # Steam curls rising off the mug's right side only, so nothing
    # competes with the milk stream on the left.
    for x, y0, y1 in ((892, 636, 508), (852, 640, 548)):
        c.bezier((x, y0), (x - 24, (y0 + y1) / 2 + 24),
                 (x + 24, (y0 + y1) / 2 - 24), (x, y1), 10, (255, 248, 236))

    # Floating Zzz by the owl's head.
    for x, y, s, wdt in ((512, 330, 40, 9), (562, 282, 30, 8), (600, 244, 22, 7)):
        c.polyline([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], wdt, PURPLE)

    # Sparkles around the pour.
    sparkle(c, 636, 612, 20)
    sparkle(c, 908, 596, 17)
    sparkle(c, 858, 726, 14)
    sparkle(c, 548, 420, 15)

    # Hand-lettered sign on the counter front.
    rrect_o(c, 92, 902, 588, 988, 18, CREAM, lw=7)
    for x in (118, 562):
        c.circle(x, 945, 7, (169, 116, 79))
    draw_text(c, "FIRST LATTE ART!", 340, 945, 4.6, INK)


def draw_owl(c):
    cx = 355
    # Ear tufts and ruffled side feathers, behind the body.
    poly_o(c, [(228, 412), (252, 298), (308, 388)], OWL_DARK, lw=7)
    poly_o(c, [(404, 388), (462, 298), (486, 414)], OWL_DARK, lw=7)
    poly_o(c, [(244, 396), (258, 330), (292, 384)], OWL_TAN, lw=4)
    poly_o(c, [(422, 384), (456, 330), (470, 398)], OWL_TAN, lw=4)
    for ang in (2.55, 2.85, 3.15, 0.0, 0.3, 0.6):
        bx, by = cx + 170 * math.cos(ang), 565 + 194 * math.sin(ang)
        tx, ty = cx + 224 * math.cos(ang), 565 + 250 * math.sin(ang)
        px, py = -math.sin(ang) * 27, math.cos(ang) * 27
        poly_o(c, [(bx + px, by + py), (tx, ty), (bx - px, by - py)], OWL, lw=5)

    # Round body, cream belly, pale face patch.
    ell_o(c, cx, 565, 180, 205, OWL, lw=8)
    c.ellipse(cx, 632, 122, 138, BELLY)
    c.ellipse(cx, 482, 130, 106, CREAM)
    for i in range(5):                                   # belly feather arcs
        c.arc(cx - 56 + i * 28, 700, 13, 10, 0.15 * math.pi, 0.85 * math.pi,
              4, (232, 204, 166))

    # Left wing tucked against the body.
    ell_o(c, 192, 624, 46, 104, OWL_DARK, lw=7, rot=18)
    for i in range(3):
        c.arc(196, 580 + i * 44, 30, 26, 0.1 * math.pi, 0.75 * math.pi, 5, OWL)

    # Wide shiny eye (left) - the one still awake.
    ell_o(c, 296, 472, 41, 47, WHITE, lw=6)
    c.circle(300, 480, 22, (92, 54, 34))
    c.circle(300, 480, 12, BLACK)
    c.circle(292, 470, 7, WHITE)
    c.circle(308, 490, 3.5, WHITE)
    c.arc(296, 452, 44, 40, 1.15 * math.pi, 1.75 * math.pi, 7, INK)  # brow

    # Half-shut eye (right) - heavy lid, lashes, pupil peeking out.
    ell_o(c, 420, 480, 39, 35, WHITE, lw=6)
    c.circle(420, 494, 16, (92, 54, 34))
    c.circle(420, 494, 8, BLACK)
    c.circle(414, 488, 4, WHITE)
    c.ellipse(420, 458, 43, 30, OWL_TAN)                 # drooping lid
    c.arc(420, 458, 43, 30, 0.08 * math.pi, 0.92 * math.pi, 7, INK)
    for dx in (-30, -10, 12, 32):                        # lashes
        c.line((420 + dx, 484), (420 + dx * 1.15, 498), 5, INK)

    # Tiny open beak, concentrating.
    poly_o(c, [(334, 516), (380, 516), (357, 546)], ORANGE, lw=5)
    poly_o(c, [(343, 546), (371, 546), (357, 564)], (214, 110, 34), lw=4)

    # Blush cheeks.
    c.ellipse(246, 542, 30, 16, PINK, rot=-12)
    c.ellipse(470, 542, 30, 16, PINK, rot=12)

    # Teal apron: straps, bib, pocket, heart patch, stitching.
    c.line((304, 586), (278, 536), 13, TEAL_DARK)
    c.line((410, 586), (436, 536), 13, TEAL_DARK)
    poly_o(c, [(292, 580), (422, 580), (454, 768), (260, 768)], TEAL, lw=7)
    c.line((292, 580), (422, 580), 10, TEAL_DARK)
    c.circle(306, 596, 8, YELLOW)
    c.circle(408, 596, 8, YELLOW)
    pts = heart_pts(357, 634, 27)
    c.poly(pts, (244, 130, 150))
    c.polyline(pts, 4, (255, 243, 218), close=True)
    rrect_o(c, 314, 682, 400, 748, 12, TEAL_DARK, lw=5)
    for x in range(326, 396, 16):                        # pocket stitches
        c.line((x, 694), (x + 8, 694), 4, CREAM)

    # Stretched wing reaching for the pitcher (tip tucks behind it).
    ell_o(c, 540, 568, 98, 42, OWL_DARK, lw=7, rot=-26)
    for i in range(3):
        c.line((560 + i * 26, 540 - i * 13), (596 + i * 26, 566 - i * 13), 5, OWL)

    # Little orange feet on the counter.
    for fx in (288, 426):
        ell_o(c, fx, 774, 44, 16, ORANGE, lw=5)
        for dx in (-18, 0, 18):
            c.line((fx + dx, 764), (fx + dx, 782), 4, (190, 96, 30))


def draw_pitcher(c):
    # Handle behind the body.
    c.bezier((600, 452), (528, 466), (532, 548), (614, 550), 24, INK)
    c.bezier((600, 452), (528, 466), (532, 548), (614, 550), 14, STEEL_DARK)
    # Tilted steel body with a pouring spout.
    poly_o(c, [(592, 432), (718, 402), (766, 440), (714, 472),
               (702, 542), (612, 564)], STEEL, lw=7)
    c.poly([(668, 416), (714, 472), (702, 542), (656, 552)], STEEL_DARK)
    ell_o(c, 655, 417, 67, 21, WHITE, lw=6, rot=-13)     # milk surface
    c.line((622, 452), (634, 536), 11, WHITE)            # highlight
    for i in range(3):                                   # measure ticks
        c.line((688, 492 + i * 20), (704, 488 + i * 20), 4, (120, 140, 150))
    # Feather fingers gripping the pitcher's lower edge.
    for dx, dy in ((0, 0), (26, -8), (50, -18)):
        ell_o(c, 606 + dx, 552 + dy, 20, 13, OWL_DARK, lw=4, rot=-24)


def draw_mug(c):
    # Saucer, then handle behind the body.
    ell_o(c, 765, 934, 182, 27, CREAM, lw=6)
    c.bezier((912, 724), (992, 738), (992, 846), (908, 858), 36, INK)
    c.bezier((912, 724), (992, 738), (992, 846), (908, 858), 24, CORAL)
    # Big coral mug body.
    rrect_o(c, 605, 662, 925, 926, 46, CORAL, lw=8)
    c.rrect(628, 700, 664, 884, 18, CORAL_LIGHT)         # highlight stripe
    # Base shading band that follows the mug's rounded bottom corners.
    band = [(612, 868), (918, 868)]
    for i in range(13):
        ang = math.pi * i / 12
        band.append((765 + 157 * math.cos(ang), 880 + 43 * math.sin(ang)))
    c.poly(band, (196, 84, 58))
    c.line((612, 868), (918, 868), 5, (196, 84, 58))
    # Rim and rich coffee surface.
    ell_o(c, 765, 668, 168, 44, CREAM, lw=7)
    c.ellipse(765, 668, 148, 35, COFFEE)
    c.arc(765, 668, 128, 28, 0.15 * math.pi, 0.7 * math.pi, 6, (146, 92, 54))


# ------------------------------------------------------------------- output
def downscale(buf):
    """Box-downscale the 2048 canvas to 1024x1024 RGB bytes."""
    out = bytearray(OUT * OUT * 3)
    stride = W * 3
    for y in range(OUT):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * OUT * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) // 4
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) // 4
    return bytes(out)


def encode_png(rgb):
    raw = bytearray()
    row = OUT * 3
    for y in range(OUT):
        raw.append(0)                                    # filter: none
        raw += rgb[y * row:(y + 1) * row]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def main():
    canvas = Canvas()
    draw_scene(canvas)
    png = encode_png(downscale(canvas.buf))

    targets = []
    try:
        os.makedirs("/output", exist_ok=True)
        targets.append("/output/entry.png")
    except OSError:
        pass
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, "entry.png"), os.path.join(os.getcwd(), "entry.png")):
        if path not in targets:
            targets.append(path)
    written = []
    for path in targets:
        try:
            with open(path, "wb") as fh:
                fh.write(png)
            written.append(path)
        except OSError:
            pass
    print("wrote %s (%d bytes, %dx%d PNG)" %
          (", ".join(written), len(png), OUT, OUT))


if __name__ == "__main__":
    main()

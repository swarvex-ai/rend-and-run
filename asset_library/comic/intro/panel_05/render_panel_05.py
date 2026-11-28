#!/usr/bin/env python3
"""Intro comic panel 05 "Factory floor" art plate, style variant 2.

Deterministic pure-stdlib renderer for the 1920x1080 art-only plate: closed eight-colour
palette (six used), flat fills, 8/4/3/2 px lines, no gradients, no baked text.
Composition follows docs/design/comic/intro-storyboard.md (panel 5). Rend's head and
glasses reuse the panel 1 construction (render_panel_01.py), scaled up.
Usage: python3 render_panel_05.py [output.png] [--check]   (default output: the game asset)
"""
import math
import os
import struct
import sys
import zlib

W, H = 1920, 1080
GND, PET, COP, VIO, LIT, CYN = range(6)
PAL = [(0x11, 0x15, 0x1E), (0x23, 0x52, 0x5B), (0xB7, 0x78, 0x50),
       (0x51, 0x43, 0x6E), (0xCA, 0xD5, 0xCF), (0x62, 0xD6, 0xCC)]
FB = bytearray(H * W)
VPX, VPY = 1500, 540  # floor vanishing point


def poly(pts, c, holes=None):
    """Even-odd scanline fill of one contour plus optional hole contours."""
    cts = [pts] + list(holes or [])
    y0 = max(0, int(min(p[1] for ct in cts for p in ct)))
    y1 = min(H - 1, int(max(p[1] for ct in cts for p in ct)))
    for y in range(y0, y1 + 1):
        yc, xs = y + 0.5, []
        for ct in cts:
            for i in range(len(ct)):
                ax, ay = ct[i]
                bx, by = ct[(i + 1) % len(ct)]
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa, xb = max(0, round(xs[k])), min(W, round(xs[k + 1]))
            if xb > xa:
                FB[y * W + xa:y * W + xb] = bytes((c,)) * (xb - xa)


def rect(x0, y0, x1, y1, c):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)


def ring(cx, cy, rx, ry, n=32):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n))
            for k in range(n)]


def ell(cx, cy, rx, ry, c):
    poly(ring(cx, cy, rx, ry), c)


def seg(a, b, w, c):
    """Straight line of exact hierarchy weight w with round-ish caps."""
    assert w in (8, 4, 3, 2), "off-hierarchy line weight %s" % w
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], c)
    for p in (a, b):
        ell(p[0], p[1], w / 2, w / 2, c)


def path(pts, w, c):
    for i in range(len(pts) - 1):
        seg(pts[i], pts[i + 1], w, c)


def outline(pts, w, c):
    path(list(pts) + [pts[0]], w, c)


def shape(pts, c, w):
    poly(pts, c)
    outline(pts, w, GND)


def limb(a, b, wa, wb, c, w):
    """Tapered limb from a to b with end widths wa, wb, outlined on both long sides."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    p = [(a[0] + nx * wa / 2, a[1] + ny * wa / 2), (b[0] + nx * wb / 2, b[1] + ny * wb / 2),
         (b[0] - nx * wb / 2, b[1] - ny * wb / 2), (a[0] - nx * wa / 2, a[1] - ny * wa / 2)]
    ell(a[0], a[1], wa / 2, wa / 2, c)
    ell(b[0], b[1], wb / 2, wb / 2, c)
    poly(p, c)
    seg(p[0], p[1], w, GND)
    seg(p[3], p[2], w, GND)
    return p


def fy(y):  # floor rows: depth z -> screen y
    return VPY + 3600.0 / y


def floor_x(xb, y):  # fan line through (xb, 1080) and the vanishing point
    return VPX + (xb - VPX) * (y - VPY) / (1080 - VPY)


def shell(cx, y0, s, body, panel, lw):
    """Unpowered humanoid shell hung head-down by the ankles from a rail hook at y0."""
    def T(pts):
        return [(cx + x * s, y0 + (420 - y) * s) for x, y in pts]
    path([(cx, y0 - 40 * s), (cx, y0 + 6 * s)], lw, GND)
    for sx in (-1, 1):  # arms dangle toward the head end
        shape(T([(sx * 44, 70), (sx * 60, 70), (sx * 74, -90), (sx * 52, -92)]), body, lw)
        shape(T([(sx * 36, 190), (sx * 12, 190), (sx * 12, 420), (sx * 34, 420)]), body, lw)  # legs
    shape(T([(-44, 66), (44, 66), (32, 176), (-32, 176)]), body, lw)  # torso, narrow waist
    shape(T([(-32, 176), (32, 176), (36, 206), (-36, 206)]), panel, lw)
    for sx in (-1, 1):
        shape(T(ring(sx * 52, 70, 20, 16, 12)), panel, lw)  # rounded shoulder caps
    poly(T([(-26, 98), (26, 98), (22, 130), (-22, 130)]), panel)
    poly(T(ring(0, 114, 30, 9, 16)), GND, holes=[T(ring(0, 114, 24, 5, 16))])  # dark chest ring
    shape(T([(-24, 4), (24, 4), (26, 54), (-26, 54)]), panel, lw)  # head
    poly(T([(-16, 24), (16, 24), (16, 32), (-16, 32)]), GND)  # sensor slot, unlit


def housing(x0, y0, x1, y1, lw):
    shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], PET, lw)
    poly([(x0 + 4, y0 + 4), (x1 - 4, y0 + 4), (x1 - 4, y0 + 10), (x0 + 4, y0 + 10)], LIT)
    for k in range(1, 4):
        xk = x0 + (x1 - x0) * k // 4
        seg((xk, y0 + 20), (xk, y1 - 6), 2, GND)


def background():
    rect(0, 0, W, H, GND)
    rect(880, 130, W, 600, VIO)  # far factory depth, upper right
    rect(560, 300, 880, 600, VIO)
    for x in (940, 1180, 1420, 1660):  # far pillars and a strip of terminal lights
        rect(x, 200, x + 40, 600, GND)
    for x in range(1250, 1800, 44):
        rect(x, 500, x + 22, 508, CYN)
    # gantry across the top third, shells hung at three depths
    rect(0, 40, W, 110, PET)
    poly([(0, 40), (W, 40), (W, 50), (0, 50)], LIT)
    path([(0, 110), (W, 110)], 4, GND)
    path([(0, 40), (W, 40)], 4, GND)
    for x in range(40, W, 160):
        seg((x, 50), (x, 110), 3, GND)
    for cx in (1130, 1330, 1540, 1760):  # far
        shell(cx, 118, 0.38, PET, LIT, 2)
    for cx in (640, 880, 1560, 1180, 1400)[:3]:  # mid
        shell(cx, 118, 0.62, LIT if cx % 2 else PET, PET if cx % 2 else LIT, 3)
    for cx in (210, 1060, 1790):  # near
        shell(cx, 118, 0.95, PET, LIT, 4)
    # floor plane and low housings along the far edge
    poly([(0, 600), (W, 600), (W, H), (0, H)], VIO)
    rows = [600, 630, 660, 690, 720, 765, 840, 940, 1054]
    ys = [fy(r) if False else r for r in rows]
    for i, y in enumerate(ys):
        nxt = ys[i + 1] if i + 1 < len(ys) else H
        lip = max(5, int((nxt - y) * 0.2))
        poly([(0, y), (W, y), (W, y + lip), (0, y + lip)], PET)
        w = 2 if y < 720 else (3 if y < 900 else 4)
        seg((0, y + lip), (W, y + lip), w, GND)
        seg((300, y + 1), (1750, y + 1), 2 if w == 2 else 4, LIT)
    for k in range(-6, 12):
        xb = 330 * k + 60
        a, b = (floor_x(xb, 600), 600), (floor_x(xb, 780), 780)
        seg(a, b, 2, GND)
        seg(b, (xb, 1080), 4, GND)
    housing(1120, 520, 1420, 640, 4)
    housing(1520, 540, 1860, 650, 4)
    housing(700, 540, 980, 640, 4)
    # hard shadow pools: left and lower right fall into ground shadow
    poly([(0, 600), (260, 600), (80, 700), (0, 720)], GND)
    poly([(1700, 860), (W, 760), (W, H), (1500, H)], GND)
    poly([(0, 960), (700, 1080), (0, 1080)], GND)


def torn_arm():
    """Torn-off humanoid arm: matte steel shell, severed cap with open cavity, dark status ring."""
    def tube(a, b, wa, wb):  # light steel body with a hard petrol shadow on the lower side
        p = limb(a, b, wa, wb, LIT, 8)
        poly([a, b, p[1], p[0]], PET)
        seg(a, b, 3, GND)
        return p
    tube((1050, 780), (1250, 800), 112, 84)
    seg((1090, 740), (1230, 756), 3, GND)
    ell(1252, 802, 46, 46, GND)  # elbow joint with cable
    ell(1252, 802, 36, 36, PET)
    path([(1252, 760), (1264, 802), (1250, 846)], 4, COP)
    tube((1280, 804), (1470, 836), 82, 58)
    seg((1340, 770), (1342, 836), 3, GND)
    # hand: palm block, four loosely curled fingers and a thumb
    shape([(1466, 804), (1540, 812), (1548, 866), (1470, 868)], LIT, 8)
    poly([(1470, 840), (1546, 846), (1548, 866), (1470, 868)], PET)
    for fx, fy_ in [(1548, 814), (1556, 830), (1558, 846), (1552, 862)]:
        shape([(1540, fy_ - 6), (fx + 38, fy_ + 6), (fx + 34, fy_ + 20), (1540, fy_ + 14)], LIT, 4)
        poly([(fx + 22, fy_ + 8), (fx + 38, fy_ + 8), (fx + 34, fy_ + 18), (fx + 22, fy_ + 18)], COP)
    shape([(1480, 866), (1520, 880), (1496, 900), (1466, 884)], LIT, 4)
    poly(ring(1470, 836, 10, 26, 12), GND, holes=[ring(1470, 836, 5, 20, 12)])
    # severed shoulder cap, open end toward Rend: dark cavity with copper coils, dark status ring
    shape(ring(1030, 778, 62, 70, 24), LIT, 8)
    poly(ring(1030, 778, 62, 70, 24)[12:] + ring(1030, 778, 62, 70, 24)[:1], PET)
    shape(ring(1018, 778, 40, 52, 24), GND, 4)
    for k in range(5):
        seg((992, 750 + 14 * k), (1044, 758 + 14 * k), 3, COP)
    seg((1010, 740), (1030, 818), 3, COP)
    poly(ring(1100, 770, 14, 60, 16), GND, holes=[ring(1100, 770, 8, 54, 16)])


def rend():
    gx, gy, s = 640, 690, 1.3  # head centre and scale

    def H_(pts):
        return [(gx + (x - 560) * s, gy + (y - 560) * s) for x, y in pts]
    # legs receding to the left, bent at the knee, boots cropped by the frame
    limb((300, 820), (150, 790), 112, 96, PET, 8)
    limb((150, 790), (30, 850), 90, 76, PET, 8)
    shape([(-20, 820), (40, 826), (56, 880), (-20, 888)], GND, 8)
    poly([(-20, 876), (54, 872), (56, 884), (-20, 892)], LIT)
    # torso on its side: jacket flaps open over a dark shirt
    shape([(300, 770), (590, 760), (610, 805), (590, 890), (300, 890)], PET, 8)
    poly([(310, 812), (596, 806), (592, 846), (310, 850)], GND)  # shirt between the open flaps
    seg((310, 812), (596, 806), 4, GND)
    seg((310, 850), (592, 846), 4, GND)
    poly([(296, 830), (340, 828), (340, 860), (296, 862)], GND)  # belt
    rect(318, 838, 330, 852, COP)
    seg((420, 770), (430, 805), 4, GND)  # fold
    # reaching arm: sleeve, rolled forearm, fist closed around the torn arm
    limb((590, 790), (760, 856), 78, 62, PET, 8)
    limb((760, 856), (930, 842), 56, 46, COP, 8)
    poly([(770, 840), (920, 832), (920, 838), (770, 846)], LIT)
    seg((800, 872), (900, 862), 4, GND)
    fist = [(918, 806), (1000, 800), (1030, 826), (1024, 868), (940, 876), (910, 850)]
    shape(fist, COP, 8)
    for fx in (948, 968, 988, 1006):  # finger gaps wrapped over the arm
        seg((fx, 806), (fx + 4, 866), 4, GND)
    seg((930, 826), (900, 806), 4, GND)  # thumb
    # propped left forearm under the chest
    limb((560, 880), (690, 884), 54, 44, COP, 8)
    shape([(676, 868), (722, 870), (726, 898), (676, 900)], COP, 4)
    # neck, head with panel 1 construction, open petrol collar
    poly([(560, 770), (640, 762), (640, 800), (570, 806)], COP)
    outline([(560, 770), (640, 762), (640, 800), (570, 806)], 4, GND)
    poly(H_([(498, 540), (514, 538), (516, 592), (502, 586)]), GND)
    face = H_([(516, 530), (560, 502), (606, 528), (612, 565), (596, 600), (560, 618), (522, 596), (512, 555)])
    poly(face, COP)
    poly(H_([(592, 542), (612, 565), (596, 600), (560, 618), (568, 602), (588, 572)]), PET)
    ear = H_([(504, 554), (514, 548), (517, 578), (507, 574)])
    shape(ear, COP, 4)
    hair = H_([(505, 552), (508, 506), (545, 488), (590, 492), (618, 516), (620, 550), (604, 528), (596, 548),
               (580, 526), (570, 546), (552, 526), (542, 548), (526, 528), (518, 552)])
    poly(hair, GND)
    # glasses: two lenses, clear bridge, dark frames; crack on the viewer-left lens only
    lens_l = H_([(522, 548), (566, 548), (566, 578), (522, 578)])
    lens_r = H_([(580, 546), (610, 546), (610, 574), (580, 574)])
    poly(lens_l, LIT)
    poly(lens_r, LIT)
    ell(*H_([(556, 569)])[0], 8, 6, GND)
    ell(*H_([(600, 563)])[0], 7, 6, GND)
    outline(lens_l, 4, GND)
    outline(lens_r, 4, GND)
    seg(*H_([(566, 555), (580, 553)]), 4, GND)  # bridge
    seg(*H_([(522, 556), (506, 551)]), 4, GND)  # temple
    crack = H_([(520, 576), (536, 562), (541, 553), (552, 546)])
    path(crack, 3, GND)
    # fringe fallen over the viewer-right lens
    poly(H_([(572, 540), (612, 540), (608, 558), (596, 550), (588, 560), (578, 548)]), GND)
    seg(*H_([(556, 600), (582, 597)]), 4, GND)  # mouth, set
    seg(*H_([(528, 551), (556, 545)]), 4, GND)  # brow
    path(H_([(505, 552), (508, 506), (545, 488), (590, 492), (618, 516), (620, 550)]), 8, GND)
    path(H_([(606, 528), (612, 565), (596, 600), (560, 618), (522, 596), (512, 555)]), 8, GND)


def build():
    background()
    # cast shadows under Rend and the arm
    poly([(60, 890), (700, 900), (760, 930), (60, 940)], GND)
    poly([(980, 860), (1560, 890), (1500, 920), (990, 900)], GND)
    torn_arm()
    rend()


def write_png(out):
    lut = [bytes(p) for p in PAL]
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += b"".join(map(lut.__getitem__, FB[y * W:(y + 1) * W]))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    with open(out, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                + chunk(b"sRGB", b"\x00") + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def report():
    names = ["GND", "PET", "COP", "VIO", "LIT", "CYN"]
    cnt = [FB.count(i) for i in range(6)]
    print("palette: %d of 8 values used, no amber (#F2B05E), no red (#992D3C)" % sum(1 for c in cnt if c))
    print("shares: " + "  ".join("%s=%.1f%%" % (n, 100.0 * c / (W * H)) for n, c in zip(names, cnt)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = args[0] if args else os.path.abspath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), *([os.pardir] * 4), "game", "assets", "comic",
        "intro_panel_05_art.png"))
    build()
    write_png(out)
    print("wrote", out)
    report()


if __name__ == "__main__":
    main()

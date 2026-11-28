#!/usr/bin/env python3
"""Intro comic panel 04 "Knock-down" — art plate, style variant 2.

Deterministic pure-stdlib renderer for the 1920x1080 art-only plate, built on
the same primitives, the same byte-identical PAL table and the same 8/4/3/2 px
line hierarchy as ../panel_01_v2/render_panel_01.py (the merged panel 1), so
both plates come from one toolchain. Composition: docs/design/comic/
intro-storyboard.md panel 4; look: docs/design/comic/style-guide-variant-2.md
(decision 0003). Writes the PNG, prints a self-check (format, palette, caption
and SFX zones, safe margin, shares) plus a side-by-side comparison with panel 1
(both from the raw pixels: palette shares, line weights, 1280x720 downscaled
readability and grayscale contrast); --preview adds a coarse ASCII map.

Usage: python3 render_panel_04.py [output.png] [--preview]
"""

import importlib.util
import math
import os
import struct
import sys
import zlib

W, H = 1920, 1080
GND, PET, COP, VIO, LIT, CYN, AMB, RED = range(8)
PAL = [
    (0x11, 0x15, 0x1E),  # ground shadow: lines, deepest shadow
    (0x23, 0x52, 0x5B),  # petrol
    (0xB7, 0x78, 0x50),  # oxidised copper
    (0x51, 0x43, 0x6E),  # far violet
    (0xCA, 0xD5, 0xCF),  # broken light edge
    (0x62, 0xD6, 0xCC),  # interaction cyan (rack lights only here)
    (0xF2, 0xB0, 0x5E),  # telegraph amber — forbidden in panel 4 (SFX is a text layer)
    (0x99, 0x2D, 0x3C),  # danger red — forbidden in panel 4 (no blood, decision 0005)
]
SAFE = 96
CAPTION = (96, 888, 596, 984)  # runtime caption box "Everything goes dark."
SFXBOX = (1180, 130, 1740, 370)  # runtime SFX box "KRAK!": keep this zone dark
GLASSES = (658, 494, 900, 598)  # glasses bbox, 240 px wide (close-up rule >=60 px)
CRACK = [(660, 576), (694, 566), (722, 584), (762, 570)]  # canonical crack, viewer-left lens

FB = bytearray(H * W)
USED = set()
def poly(pts, c):
    """Even-odd scanline fill of one contour."""
    ymin = min(p[1] for p in pts)
    ymax = max(p[1] for p in pts)
    for y in range(max(0, int(ymin)), min(H - 1, int(ymax)) + 1):
        yc = y + 0.5
        xs = []
        n = len(pts)
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        xs.sort()
        row = y * W
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, round(xs[k]))
            xb = min(W, round(xs[k + 1]))
            if xb > xa:
                FB[row + xa:row + xb] = bytes((c,)) * (xb - xa)
def rect(x0, y0, x1, y1, c):
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
def rrect_pts(x0, y0, x1, y1, r, n=5):
    corners = ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
               (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180))
    return [(cx + r * math.cos(math.radians(a0 + 90 * k / n)),
             cy + r * math.sin(math.radians(a0 + 90 * k / n)))
            for cx, cy, a0 in corners for k in range(n + 1)]
def octa(cx, cy, r, c):
    ang = [math.radians(22.5 + 45 * k) for k in range(8)]
    poly([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in ang], c)
def seg(a, b, w, c):
    """Straight line of exact weight w with square caps and round joins."""
    if w not in (8, 4, 3, 2):
        raise ValueError("off-hierarchy line weight %s" % w)
    USED.add(w)
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    hw = w / 2.0
    nx, ny = -uy * hw, ux * hw
    ax, ay = a[0] + ux * hw, a[1] + uy * hw
    bx, by = b[0] + ux * hw, b[1] + uy * hw
    poly([(ax + nx, ay + ny), (bx + nx, by + ny),
          (bx - nx, by - ny), (ax - nx, ay - ny)], c)
    octa(a[0], a[1], hw, c)
    octa(b[0], b[1], hw, c)
def path(pts, w, c):
    for i in range(len(pts) - 1):
        seg(pts[i], pts[i + 1], w, c)
def fill(pts, c, w=0):
    poly(pts, c)
    if w:
        path(pts + [pts[0]], w, GND)
def build():
    rect(0, 0, W, H, GND)  # lights-out base: every edge falls to ground shadow

    # Depth: violet lab wall upper-left, fog bank fading into the dark left
    # side, thin violet strip behind the server rack.
    rect(240, 140, 640, 430, VIO)
    path([(240, 140), (640, 140), (640, 430)], 2, GND)
    seg((286, 236), (596, 236), 2, LIT)  # distant ceiling strip, already dead
    rect(240, 430, 640, 880, VIO)
    seg((640, 430), (640, 880), 2, GND)
    seg((240, 140), (240, 880), 2, LIT)  # fog edge catching the work light
    seg((240, 880), (640, 880), 2, LIT)
    rect(1332, 372, 1404, 984, VIO)
    seg((1332, 372), (1332, 984), 2, GND)

    # Single work light upper left (hard key for the whole panel).
    rect(320, 22, 490, 52, PET)
    path([(320, 22), (490, 22), (490, 52)], 4, GND)
    rect(328, 52, 482, 60, LIT)
    seg((380, 0), (380, 22), 2, VIO)

    # Server rack, right third x 1404-1828: dark top band (lights going out),
    # petrol bodies below, three cyan lights in the top lit row, dark terminal
    # slots in the rows below, dead bottom band.
    for x0 in (1404, 1548, 1692):
        x1 = min(x0 + 148, 1828)
        rect(x0, 230, x1, 940, PET)
        seg((x0, 96), (x0, 940), 2, LIT)  # rack edge separated from the dark
        seg((x0, 230), (x1, 230), 2, LIT)
        for vy in (150, 190):
            seg((x0 + 14, vy), (x1 - 14, vy), 2, LIT)  # dead upper band ticks
        for vy in range(300, 930, 46):
            seg((x0 + 14, vy), (x1 - 14, vy), 2, GND)  # petrol vent ticks
        for sy in (320, 386, 452, 518, 584, 650, 716, 782, 848, 914):
            rect(x0 + 16, sy, x0 + 34, sy + 12, GND)  # terminal lights, dead
        if x1 >= 1828:
            seg((x1, 96), (x1, 940), 2, LIT)
    for x0 in (1404, 1548, 1692):  # top row still lit: three cyan lights
        rect(x0 + 16, 244, x0 + 34, 258, CYN)
    rect(620, 930, 1920, 1013, PET)  # floor plane lit band, foreground sinks to shadow
    seg((620, 930), (1920, 930), 2, LIT)

    # Rend: head and upper torso, center-left, mid-slam, head snapping back.
    torso = [(628, 1080), (602, 926), (622, 812), (700, 742), (782, 712),
             (886, 708), (994, 736), (1086, 638), (1188, 608), (1272, 658),
             (1336, 810), (1400, 1080)]
    poly(torso, PET)
    path(torso, 8, GND)
    poly([(764, 720), (880, 716), (896, 1080), (744, 1080)], GND)  # dark shirt
    for lap in ([(708, 748), (774, 730), (762, 866), (704, 850)],
                [(894, 726), (960, 750), (972, 864), (908, 870)]):
        fill(lap, PET, 4)  # open jacket lapels
    bunch = [(1044, 556), (1204, 542), (1288, 634), (1252, 748), (1116, 770), (1026, 672)]
    fill(bunch, PET, 4)  # jacket bunched in the fist at (1150, 620)
    for a in ((1060, 566), (1040, 664), (1104, 756), (1200, 744), (1272, 648), (1194, 552)):
        seg(a, (1150, 620), 4, GND)  # folds pulled to the grip point

    rect(762, 700, 862, 764, COP)  # neck
    poly([(762, 700), (862, 700), (848, 728), (776, 728)], GND)  # chin shadow
    face = [(594, 580), (608, 462), (692, 392), (824, 386), (924, 450),
            (948, 566), (910, 680), (814, 740), (700, 724), (604, 638)]
    poly(face, COP)
    poly([(894, 486), (948, 566), (910, 680), (814, 740), (850, 662),
          (874, 566), (878, 506)], PET)  # hard cel shadow, light from above left
    poly([(628, 596), (658, 570), (688, 578), (662, 612), (634, 626)], LIT)  # one highlight
    ear = [(578, 570), (594, 560), (598, 612), (584, 606)]
    fill(ear, COP, 4)
    hair = [(586, 576), (590, 458), (674, 388), (792, 374), (884, 410), (940, 490),
            (944, 576), (918, 466), (898, 506), (868, 464), (840, 504), (812, 462),
            (784, 504), (756, 464), (728, 504), (700, 466), (664, 508), (636, 468), (602, 510)]
    poly(hair, GND)  # dark fringe band, hero_portrait curtain cut
    fill([(780, 606), (804, 650), (774, 658)], COP)  # nose
    seg((774, 658), (804, 650), 3, GND)
    seg((742, 680), (834, 674), 4, GND)  # clenched jaw
    seg((848, 658), (872, 636), 4, GND)
    path(hair[:7], 8, GND)  # outer contours of the head
    path(face[4:], 8, GND)

    # Glasses: 240 px wide, both lenses and the bridge visible, dark frames.
    lens_l = rrect_pts(658, 502, 792, 594, 8)
    lens_r = rrect_pts(816, 496, 900, 588, 8)
    poly(lens_l, LIT)
    poly(lens_r, LIT)
    path(lens_l + [lens_l[0]], 4, GND)
    path(lens_r + [lens_r[0]], 4, GND)
    seg((792, 512), (816, 508), 4, GND)  # bridge
    seg((658, 518), (630, 512), 4, GND)  # temple
    seg((690, 556), (744, 560), 4, GND)  # eyes shut
    seg((830, 550), (884, 546), 4, GND)
    seg((692, 534), (748, 538), 4, GND)  # pressed brows
    seg((828, 528), (880, 524), 4, GND)
    path(CRACK, 3, GND)  # the crack: viewer-left lens, from the frame edge

    rect(944, 140, 1176, 152, COP)  # copper busbar pipes, same lab language as panel 1
    rect(944, 162, 1176, 172, COP)
    path([(944, 152), (1176, 152)], 2, GND)
    path([(944, 172), (1176, 172)], 2, GND)

    # Brute's metal hand from the right edge: matte LIT shell plates, 3 px
    # GND joint gaps, COP wear at the fingertips, machine thumb with a slot.
    fill([(1920, 330), (1920, 900), (1660, 868), (1636, 378)], LIT)  # forearm
    fill([(1636, 378), (1660, 868), (1560, 878), (1548, 390)], LIT)  # wrist
    fill([(1548, 390), (1560, 878), (1330, 902), (1310, 412)], LIT)  # palm
    seg((1640, 378), (1664, 868), 3, GND)  # joint gaps
    seg((1554, 390), (1566, 876), 3, GND)
    seg((1452, 394), (1464, 884), 4, GND)  # shell plate seams
    seg((1382, 402), (1392, 892), 4, GND)
    fill([(1310, 560), (1330, 556), (1334, 700), (1314, 704)], COP)  # palm-edge wear
    for pb, db, tb in (
            ([(1314, 418), (1150, 406), (1140, 492), (1320, 504)],
             [(1150, 406), (1046, 426), (1058, 508), (1140, 492)],
             [(1046, 426), (1072, 420), (1082, 498), (1058, 508)]),
            ([(1318, 512), (1142, 500), (1134, 588), (1322, 600)],
             [(1142, 500), (1038, 520), (1050, 604), (1134, 588)],
             [(1038, 520), (1064, 514), (1074, 594), (1050, 604)]),
            ([(1322, 608), (1150, 596), (1144, 684), (1326, 696)],
             [(1150, 596), (1048, 616), (1060, 700), (1144, 684)],
             [(1048, 616), (1074, 610), (1084, 690), (1060, 700)]),
            ([(1326, 722), (1176, 714), (1170, 796), (1328, 804)],
             [(1176, 714), (1084, 730), (1096, 808), (1170, 796)],
             [(1084, 730), (1108, 724), (1116, 800), (1096, 808)])):
        fill(pb, LIT, 4)  # proximal phalanges overlapping the chest
        fill(db, LIT, 4)  # distal phalanges
        seg(pb[1], pb[2], 3, GND)  # knuckle joint gap
        fill(tb, COP, 4)  # fingertip contact wear
    fill([(1420, 866), (1280, 906), (1296, 962), (1436, 918)], LIT, 4)  # thumb
    fill([(1280, 906), (1140, 928), (1152, 982), (1296, 962)], LIT, 4)
    seg((1280, 906), (1296, 962), 3, GND)
    fill([(1140, 928), (1164, 922), (1174, 976), (1152, 982)], COP, 4)
    rect(1198, 938, 1238, 952, GND)  # sensor slot in the machine thumb
    path([(1920, 330), (1636, 378), (1548, 390), (1310, 412), (1150, 406), (1046, 426)], 8, GND)
    path([(1920, 900), (1660, 868), (1560, 878), (1330, 902), (1170, 796), (1084, 730)], 8, GND)
    path([(1436, 918), (1296, 962), (1152, 982), (1140, 928)], 8, GND)

    # Rim light from the work light: 2 px LIT so dark hair and jacket read
    # against the lights-out background.
    path([(586, 576), (590, 458), (674, 388), (768, 378)], 2, LIT)
    path([(602, 926), (622, 812), (700, 742), (782, 712)], 2, LIT)
    path([(1636, 382), (1310, 416), (1150, 410), (1046, 430)], 2, LIT)
def write_png(path_out):
    lut = [bytes(p) for p in PAL]
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += b"".join(map(lut.__getitem__, FB[y * W:(y + 1) * W]))

    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"sRGB", b"\x00")
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path_out, "wb") as f:
        f.write(png)
def decode(path_in):
    """Decode the written file back to a flat index buffer, verifying chunks."""
    data = open(path_in, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos, idat, ihdr, chunks = 8, b"", None, []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        assert struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0] \
            == zlib.crc32(tag + body) & 0xFFFFFFFF, "CRC mismatch in %s" % tag
        chunks.append(tag.decode())
        if tag == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        if tag == b"IDAT":
            idat += body
        pos += 12 + ln
    assert ihdr[:2] == (W, H) and ihdr[2:4] == (8, 2) \
        and ihdr[6] == 0, "wrong PNG header"
    assert "sRGB" in chunks, "missing sRGB chunk"
    raw = zlib.decompress(idat)
    fb = bytearray(H * W)
    inv = {p: i for i, p in enumerate(PAL)}
    for y in range(H):
        row = raw[y * (W * 3 + 1):(y + 1) * (W * 3 + 1)]
        assert row[0] == 0, "unexpected filter type"
        for x in range(W):
            rgb = tuple(row[1 + 3 * x:4 + 3 * x])
            assert rgb in inv, "off-palette colour %s" % (rgb,)
            fb[y * W + x] = inv[rgb]
    return fb, chunks
def shares(fb):
    cnt = [0] * 8
    for c in fb:
        cnt[c] += 1
    return [100.0 * c / (W * H) for c in cnt]
def fmt(sh):
    names = "GND PET COP VIO LIT CYN".split()
    return "  ".join("%s=%.1f%%" % (n, v) for n, v in zip(names, sh) if v > 0.001)
def lum(c):
    r, g, b = PAL[c]
    return 0.299 * r + 0.587 * g + 0.114 * b
def down(fb):  # 1280x720 proxy: 3x3 majority block -> 640x360, shown 2x
    d = bytearray(360 * 640)
    for by in range(360):
        for bx in range(640):
            cnt = [0] * 8
            for yy in range(by * 3, by * 3 + 3):
                for xx in range(bx * 3, bx * 3 + 3):
                    cnt[fb[yy * W + xx]] += 1
            d[by * 640 + bx] = max(range(8), key=lambda i: cnt[i])
    return d
def mode(fb, cx, cy, r=12):
    cnt = {}
    for y in range(cy - r, cy + r):
        for x in range(cx - r, cx + r):
            c = fb[y * W + x]
            cnt[c] = cnt.get(c, 0) + 1
    return max(cnt, key=cnt.get)
def check_plate(fb):
    sh = shares(fb)
    names = "GND PET COP VIO LIT CYN AMB RED".split()
    print("palette shares: %s | amber %.4f%% red %.4f%%" % (fmt(sh), sh[6], sh[7]))
    assert sh[6] == 0 and sh[7] == 0, "amber or red pixels present"
    cyan = sum(1 for c in fb if c == CYN)
    print("rack terminal lights: %d cyan px = 3 lit blocks (top row), rows below dark" % cyan)
    assert cyan == 3 * 18 * 14, "expected exactly three rack lights"
    cap = {fb[y * W + x] for y in range(CAPTION[1], CAPTION[3]) for x in range(CAPTION[0], CAPTION[2])}
    assert cap == {GND}, "caption zone not a quiet flat dark"
    sfx = {}
    for y in range(SFXBOX[1], SFXBOX[3]):
        for x in range(SFXBOX[0], SFXBOX[2]):
            sfx[fb[y * W + x]] = sfx.get(fb[y * W + x], 0) + 1
    frac = sfx.get(GND, 0) / ((SFXBOX[2] - SFXBOX[0]) * (SFXBOX[3] - SFXBOX[1]))
    print("caption box %s: flat #11151E; SFX box %s: colours %s, %.0f%% #11151E"
          % (CAPTION, SFXBOX, sorted(names[i] for i in sfx), 100 * frac))
    area = (SFXBOX[2] - SFXBOX[0]) * (SFXBOX[3] - SFXBOX[1])
    a_delta = min(abs(lum(AMB) - lum(c)) for c, n in sfx.items() if n > 0.05 * area)
    print("amber SFX fill vs dominant SFX-box colours: min luminance delta %.0f" % a_delta)
    assert frac >= 0.6 and a_delta >= 40, "SFX zone not readable for amber lettering"
    band = [fb[y * W + x] for y in range(H) for x in range(W)
            if x < 67 or x >= W - 67 or y < 67 or y >= H - 67]  # outer 20 % of area
    bf = sum(1 for c in band if c == GND) / len(band)
    print("outer band (20 %% of area): %.0f %% #11151E (lights-out edge)" % (100 * bf))
    assert bf >= 0.74, "outer band not dark enough"
    out = sum(1 for y in range(H) for x in range(W)
              if fb[y * W + x] == COP and (x < SAFE or x >= W - SAFE or y < SAFE or y >= H - SAFE))
    print("safe margin: %d copper (skin/wear) pixels outside the 96 px margin" % out)
    assert out == 0
    assert USED == {8, 4, 3, 2}, "line weights used: %s" % sorted(USED)
    print("line weights used: 8, 4, 3, 2 px (hierarchy complete)")
def readability(fb, glasses, label, min_lit, crack=None):
    d = down(fb)
    gx0, gy0, gx1, gy1 = glasses
    lit = sum(1 for y in range(gy0 // 3, gy1 // 3)
              for x in range(gx0 // 3, gx1 // 3) if d[y * 640 + x] == LIT)
    msg = "%s @1280x720: lens pixels %d" % (label, lit)
    assert lit >= min_lit, "%s unreadable at 1280x720" % label
    if crack:  # 3 px line survival: 3x3 blocks with >=3 GND px (~2 px at 720p)
        cx0, cy0, cx1, cy1 = crack
        blocks = 0
        for by in range(cy0 // 3, cy1 // 3 + 1):
            for bx in range(cx0 // 3, cx1 // 3 + 1):
                n = sum(1 for yy in range(by * 3, by * 3 + 3)
                        for xx in range(bx * 3, bx * 3 + 3) if fb[yy * W + xx] == GND)
                blocks += 1 if n >= 3 else 0
        msg += ", crack blocks %d" % blocks
        assert blocks >= 40, "crack vanishes at 1280x720"
    print(msg)
def gray_pairs(fb, pairs):
    out = []
    for name, a, b, ra, rb in pairs:
        ca, cb = mode(fb, a[0], a[1], ra), mode(fb, b[0], b[1], rb)
        out.append((name, "%s/%s %.0f" % ("GND PET COP VIO LIT CYN".split()[ca],
                                          "GND PET COP VIO LIT CYN".split()[cb], abs(lum(ca) - lum(cb)))))
    print("grayscale contrast (min pair): " + "  ".join("%s %s" % (n, v) for n, v in out))
    assert all(float(v.split()[-1]) >= 40 for _, v in out), "grayscale contrast below 40"
def load_panel1():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     os.pardir, "panel_01_v2", "render_panel_01.py")
    spec = importlib.util.spec_from_file_location("render_panel_01", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.build()
    return mod
def compare(p1):
    print("--- side-by-side with panel 1 (merged plate) ---")
    assert PAL == p1.PAL, "palette table differs from panel 1"
    print("palette table: byte-identical to render_panel_01.py PAL")
    print("panel 1 shares: %s" % fmt(shares(p1.FB)))
    print("panel 4 shares: %s" % fmt(shares(FB)))
    print("line weights: panel 1 %s, panel 4 %s"
          % (sorted(p1.USED_WEIGHTS, reverse=True), sorted(USED, reverse=True)))
    assert p1.USED_WEIGHTS == USED == {8, 4, 3, 2}
    readability(p1.FB, (522, 544, 612, 580), "panel 1 glasses", 80)
    readability(FB, GLASSES, "panel 4 glasses", 1200, crack=(664, 560, 760, 592))
    gray_pairs(FB, [("lens/face", (724, 570), (676, 640), 12, 12),
                    ("face/hair", (700, 650), (700, 410), 12, 10),
                    ("shell/joint", (1500, 620), (1651, 610), 12, 2),
                    ("jacket/shadow-shirt", (664, 880), (818, 940), 12, 12),
                    ("rack-light/dark-rack", (1429, 251), (1420, 180), 6, 12)])
def preview():
    chars = ".~cv#*AR"
    for by in range(0, H, 40):
        line = ""
        for bx in range(0, W, 40):
            cnt = {}
            for y in range(by, by + 40, 4):
                for x in range(bx, bx + 40, 4):
                    cnt[FB[y * W + x]] = cnt.get(FB[y * W + x], 0) + 1
            line += chars[max(cnt, key=cnt.get)]
        print(line)
def main():
    args = [a for a in sys.argv[1:] if a != "--preview"]
    out = args[0] if args else os.path.abspath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), *([os.pardir] * 4),
        "game", "assets", "comic", "intro_panel_04_art.png"))
    build()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    write_png(out)
    print("wrote", out)
    fb, chunks = decode(out)
    print("format: PNG %dx%d 8-bit RGB (colour type 2), non-interlaced, chunks %s"
          % (W, H, ",".join(chunks)))
    check_plate(fb)
    compare(load_panel1())
    if "--preview" in sys.argv:
        preview()

if __name__ == "__main__":
    main()

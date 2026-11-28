#!/usr/bin/env python3
"""Intro comic panel 01 "Night desk", style variant 2, art variant 1.

Pure-stdlib, deterministic rasterizer: an index framebuffer in the closed palette
(hard edges, no anti-aliasing, so no colour outside the palette can appear), written
as a 1920x1080 sRGB PNG. Art only, no letters. Usage: python3 render_panel_01.py [out.png]
"""
import math, struct, sys, zlib

W, H = 1920, 1080
G, P, C, V, L, Y = range(6)  # ground, petrol, copper, violet, light, cyan (no amber, no red)
PAL = [(0x11, 0x15, 0x1E), (0x23, 0x52, 0x5B), (0xB7, 0x78, 0x50),
       (0x51, 0x43, 0x6E), (0xCA, 0xD5, 0xCF), (0x62, 0xD6, 0xCC)]
FB = bytearray([V]) * (W * H)


def poly(pts, c):
	"""Even-odd scanline fill."""
	ys = [p[1] for p in pts]
	n = len(pts)
	for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
		yc = y + 0.5
		xs = sorted(a[0] + (yc - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
			for a, b in zip(pts, pts[1:] + pts[:1]) if (a[1] <= yc < b[1]) or (b[1] <= yc < a[1]))
		for i in range(0, len(xs) - 1, 2):
			x0, x1 = max(0, round(xs[i])), min(W, round(xs[i + 1]))
			if x1 > x0:
				FB[y * W + x0:y * W + x1] = bytes([c]) * (x1 - x0)


def rect(x0, y0, x1, y1, c):
	poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)


def disc(cx, cy, r, c):
	poly([(cx + r * math.cos(t * math.pi / 12), cy + r * math.sin(t * math.pi / 12)) for t in range(24)], c)


def ell(cx, cy, rx, ry, c):
	poly([(cx + rx * math.cos(t * math.pi / 16), cy + ry * math.sin(t * math.pi / 16)) for t in range(32)], c)


def line(a, b, w, c):
	dx, dy = b[0] - a[0], b[1] - a[1]
	d = math.hypot(dx, dy) or 1
	nx, ny = -dy / d * w / 2, dx / d * w / 2
	poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], c)
	if w >= 3:
		disc(a[0], a[1], w / 2, c)
		disc(b[0], b[1], w / 2, c)


def path(pts, w, c, closed=False):
	for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])):
		line(a, b, w, c)


def shape(pts, fill, w, lc=G):
	poly(pts, fill)
	path(pts, w, lc, True)


def box(x0, y0, x1, y1, fill, w, lc=G):
	shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, w, lc)


def head(pts):
	"""Scale the head group 1.3x about the chin anchor (545, 590)."""
	return [(545 + (x - 545) * 1.3, 590 + (y - 590) * 1.3) for x, y in pts]


def background():
	# far lab depth: violet wall, ceiling beams, server wall (top and right thirds)
	for x in (900, 1300, 1700):
		rect(x, 40, x + 160, 52, L)
	for x0 in range(800, 1920, 124):
		for (y0, y1) in ((0, 250), (250, 830)):
			if y0 == 250 and x0 < 1180:
				continue
			box(x0, y0 - 8, x0 + 124, y1, V, 2)
			for y in range(y0 + 20, y1 - 10, 28):
				line((x0 + 14, y), (x0 + 84, y), 2, G)
				disc(x0 + 102, y, 3, Y if (x0 // 124 + y // 28) % 3 == 0 else G)
	rect(0, 700, 800, 830, G)  # dark floor behind the chair
	line((0, 700), (800, 700), 2, G)
	for x in (150, 700):  # distant dormant machines, silhouettes only
		shape([(x, 700), (x + 12, 560), (x + 60, 556), (x + 72, 700)], G, 2, P)
		shape([(x + 22, 520), (x + 50, 520), (x + 52, 556), (x + 20, 556)], G, 2, P)


def monitors():
	rect(920, 560, 960, 840, P)  # stand
	path([(920, 560), (920, 840)], 4, G)
	path([(960, 560), (960, 840)], 4, G)
	box(760, 268, 1130, 580, P, 4)  # main shell
	box(780, 288, 1110, 520, G, 4)
	for i, x in enumerate((860, 945, 1030)):  # skeleton, three poses: teaching it to move
		o = (i - 1) * 14
		disc(x, 340, 10, Y)
		pts = [(x, 355), (x, 420)]
		path(pts, 4, Y)
		path([(x, 372), (x - 24 + o, 400), (x - 30 + o, 430)], 4, Y)
		path([(x, 372), (x + 24 + o, 392), (x + 34 + o, 372)], 4, Y)
		path([(x, 420), (x - 22 + o, 465), (x - 24, 505)], 4, Y)
		path([(x, 420), (x + 24 - o, 462), (x + 36, 505)], 4, Y)
		for p in ((x, 372), (x, 420)):
			disc(p[0], p[1], 5, L)
	rect(790, 530, 1100, 570, G)  # timeline
	for x in range(800, 1090, 24):
		rect(x, 540, x + 14, 540 + 6 + (x // 24 * 7) % 18, Y)
	line((790, 548), (1100, 548), 2, P)
	box(1160, 330, 1420, 560, P, 4)  # second screen: abstract curve and bars
	box(1176, 346, 1404, 544, G, 3)
	path([(1190, 500), (1230, 450), (1270, 470), (1310, 395), (1350, 420), (1392, 366)], 4, Y)
	for k, x in enumerate(range(1196, 1396, 22)):
		rect(x, 530 - 6 - (k * 5) % 14, x + 10, 530, V)
	rect(1270, 560, 1310, 840, P)
	path([(1270, 560), (1270, 840)], 4, G)
	path([(1310, 560), (1310, 840)], 4, G)


def rend_back():
	shape([(330, 640), (420, 620), (430, 840), (330, 840)], G, 4, P)  # chair back
	line((330, 640), (420, 620), 4, L)
	# jacket (open, petrol), hunched forward; dark shirt in the opening
	shape([(400, 740), (450, 700), (560, 690), (640, 750), (650, 840), (390, 840)], P, 8)
	shape([(560, 700), (640, 760), (650, 840), (560, 840)], G, 4)
	line((560, 700), (640, 760), 4, L)  # lapel edge
	path([(450, 700), (400, 740), (390, 840)], 4, L)  # rim light from above left
	shape([(530, 640), (600, 636), (606, 700), (545, 706)], C, 8)  # neck
	poly([(572, 640), (606, 700), (575, 706)], P)


def rend_head():
	face = head([(470, 500), (560, 495), (612, 518), (620, 562), (642, 590), (620, 600), (620, 622),
		(592, 640), (530, 640), (484, 612), (466, 560)])
	shape(face, C, 8)
	poly(head([(468, 540), (508, 520), (520, 600), (545, 640), (530, 640), (484, 612), (466, 560)]), P)
	path(face, 8, G, True)
	ell(*head([(500, 572)])[0], 11, 17, C)
	path(head([(494, 562), (506, 560), (508, 580)]), 4, G)
	hair = head([(462, 528), (452, 486), (478, 452), (498, 426), (518, 446), (538, 414), (562, 440), (586, 426),
		(602, 454), (628, 466), (620, 492), (606, 520), (590, 502), (572, 520), (552, 500), (530, 520), (506, 506), (486, 540)])
	shape(hair, G, 8)
	for strand in ([(480, 470), (505, 450)], [(530, 450), (545, 432)], [(572, 454), (590, 440)], [(520, 478), (556, 470)]):
		path(head(strand), 4, P)
	path(head([(470, 484), (486, 458)]), 4, L)  # light on the fringe
	path(head([(548, 508), (572, 498), (594, 508)]), 4, P)
	# glasses: two lenses on dark frames with a clear bridge, intact
	(a, b, c2, d), (e, f, g, h) = [head([(x0, 528), (x1, 528), (x1, 566), (x0, 566)]) for x0, x1 in ((508, 556), (574, 606))]
	for (p0, p1, p2, p3), ww in (((a, b, c2, d), 8), ((e, f, g, h), 8)):
		shape([p0, p1, p2, p3], Y, ww)
		path([(p0[0] + 10, p3[1] - 8), (p0[0] + 24, p0[1] + 8)], 4, L)
	line((b[0] + 4, (b[1] + c2[1]) / 2 - 6), (e[0] - 4, (e[1] + h[1]) / 2 - 6), 6, G)
	line((a[0], a[1] + 12), head([(486, 548)])[0], 6, G)
	path(head([(512, 514), (550, 520)]), 4, G)  # brows, calm frown
	path(head([(578, 520), (606, 512)]), 4, G)
	path(head([(572, 614), (604, 610)]), 4, G)
	path(head([(634, 590), (622, 596)]), 4, G)


def desk():
	rect(0, 830, W, 975, P)  # top face
	line((0, 832), (W, 832), 4, L)
	rect(0, 975, W, H, G)
	line((0, 975), (W, 975), 8, G)
	path([(0, 1020), (W, 1020)], 4, P)
	poly([(1000, 840), (1400, 840), (1280, 975), (880, 975)], G)  # hard shadow to lower right of the screens
	poly([(0, 980), (W, 980), (W, 984), (0, 984)], G)
	for x in (620, 1500):
		line((x, 1020), (x, H), 4, P)


def props_and_hands():
	# keyboard
	shape([(650, 880), (960, 880), (990, 930), (620, 930)], G, 4, G)
	for x in range(664, 960, 24):
		line((x, 896), (x + 10, 896), 4, P)
		line((x - 8, 912), (x + 2, 912), 4, P)
	# half-built hand on the desk, palm up: shell, cavity, coils, no ring
	shape([(1250, 900), (1275, 850), (1340, 846), (1370, 880), (1358, 930), (1280, 940)], P, 4)
	poly([(1280, 872), (1330, 868), (1346, 900), (1296, 912)], G)
	for k in range(3):
		path([(1286 + k * 18, 876 + k * 6), (1300 + k * 18, 898 + k * 4)], 3, C)
	for k, (x, y, ex, ey) in enumerate(((1278, 850, 1262, 800), (1308, 846, 1308, 786), (1338, 848, 1356, 792), (1368, 872, 1408, 836))):
		shape([(x - 9, y), (x + 9, y), (ex + 7, ey), (ex - 7, ey)], P if k != 1 else L, 3)
	path([(1250, 900), (1226, 934), (1190, 930)], 3, C)  # trailing coil
	# mug, cold
	shape([(1480, 840), (1560, 840), (1556, 920), (1484, 920)], L, 4)
	poly([(1528, 842), (1558, 842), (1554, 918), (1526, 918)], P)
	path([(1560, 856), (1588, 862), (1586, 898), (1556, 904)], 4, G)
	ell(1520, 842, 40, 8, G)
	# arms and hands: sleeve, strong copper forearm, tech band, fingers on the keys
	for dx, dy, shade in ((70, -22, True), (0, 0, False)):
		sk = P if shade else C
		shape([(430 + dx, 700 + dy), (500 + dx, 690 + dy), (600 + dx, 800 + dy), (530 + dx, 830 + dy)], P, 8)
		line((430 + dx, 700 + dy), (530 + dx, 830 + dy), 4, L if not shade else P)
		shape([(560 + dx, 780 + dy), (610 + dx, 810 + dy), (700 + dx, 868 + dy), (688 + dx, 912 + dy), (580 + dx, 850 + dy)], sk, 8)
		if not shade:
			poly([(588, 840), (690, 906), (700, 880)], P)
			path([(600, 800), (690, 866)], 4, L)
		shape([(672 + dx, 872 + dy), (700 + dx, 860 + dy), (716 + dx, 900 + dy), (688 + dx, 912 + dy)], G, 4)
		disc(704 + dx, 884 + dy, 4, Y)
		shape([(710 + dx, 862 + dy), (770 + dx, 870 + dy), (800 + dx, 890 + dy), (790 + dx, 906 + dy),
			(716 + dx, 906 + dy)], sk, 4)
		for fx in (742, 764, 786):
			line((fx + dx, 872 + dy), (fx + 4 + dx, 904 + dy), 4, G)


def mullions():
	for x in (240, 1680):
		rect(x - 4, 0, x + 4, H, G)


def write(out):
	raw = b"".join(b"\0" + b"".join(bytes(PAL[v]) for v in FB[y * W:(y + 1) * W]) for y in range(H))
	def chunk(t, d):
		return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
	png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"sRGB", b"\0")
		+ chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
	open(out, "wb").write(png)
	used = sorted(set(FB))
	print("palette indices used:", used, "of", len(PAL), "- amber and red never drawn")
	print("caption zone (96,96)-(776,236) colours:", sorted({FB[y * W + x] for y in range(96, 236) for x in range(96, 776)}))


if __name__ == "__main__":
	background(); monitors(); rend_back(); rend_head(); desk(); props_and_hands(); mullions()
	write(sys.argv[1] if len(sys.argv) > 1 else "../../../../game/assets/comic/intro_panel_01_art.png")

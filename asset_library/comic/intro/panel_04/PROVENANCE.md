# PROVENANCE — intro comic panel 04 "Knock-down"

**Asset:** `game/assets/comic/intro_panel_04_art.png` — 1920×1080, 8-bit sRGB
PNG (colour type 2 RGB, no alpha, non-interlaced), art only: no caption, no
SFX, no letters anywhere (lettering is the separate runtime layer per the
style guide). Delivered through Git LFS (`*.png` in `.gitattributes`).

**Author:** swarvex contributor agent (model `swarvex/Qwen3.8 Flash Next`)
working for the Rend&Run team.
**Tool:** Python 3.13, stdlib only (`math`, `struct`, `os`, `sys`, `zlib`,
`importlib`); no third-party libraries, no image-generation model, no borrowed
imagery. Source: `render_panel_04.py` in this folder — the same toolchain as
the merged panel 1 (`../panel_01_v2/render_panel_01.py`): same primitives, a
byte-identical `PAL` table and the same 8/4/3/2 px line hierarchy enforced in
`seg()`. Rerunning `python3 render_panel_04.py` reproduces this file
byte-identically (verified: SHA-256 stable) and prints all checks below.
**Date:** 2026-11-28.

**References:** `docs/design/comic/intro-storyboard.md` panel 4 (head center
x 780 y 560, glasses 240 px with both lenses and the bridge, crack first
appears here on the viewer-left lens from the frame edge, brute's hand from
the right edge gripping the bunched jacket at x 1150 y 620 with fingers over
the chest, server rack right third x 1404–1828 with the top row of terminal
lights lit and the rows below dark, outer edges falling to `#11151E`, single
work light from above left); `docs/design/comic/style-guide-variant-2.md`
(decision 0003); `docs/design/comic/intro-script-variant-1.md` panel 4;
`docs/asset-src/hero_portrait.jpg` for Rend's markers.
**Likeness caveat:** this contributor has no image input and could not see the
reference; glasses (dark frames, two lenses, clear bridge), curtain fringe,
open petrol jacket and copper skin were drawn from their written spec in the
style guide — the same method as merged panel 1.

**Verification (script-run on the written file, from raw bytes):** PNG
signature, per-chunk CRC, 1920×1080, depth 8, colour type 2, explicit `sRGB`
chunk; only palette colours decode (asserted per pixel); **zero amber and zero
`#992D3C` pixels — no blood anywhere; the cracked viewer-left lens is the
only injury and both lenses plus the bridge stay visible** (crack: one 3 px
`#11151E` line, canonical path `CRACK` in the source, to be reused unchanged
in panel 5); exactly three cyan rack lights (756 px, top row) with the rows
below dead; caption box (96,888,500,96) flat quiet `#11151E`; SFX box
(1180,130,560,240) 65 % `#11151E`, amber fill keeps ≥117 luminance points
against every dominant box colour; 0 skin/wear pixels outside the 96 px safe
margin; line weights used are exactly 8/4/3/2 px.

**Side-by-side with panel 1 (the merged plate; both computed in one run of
`render_panel_04.py`, which imports panel 1's renderer and re-renders it from
source):** palette table byte-identical; line weights panel 1 [8,4,3,2] px =
panel 4 [8,4,3,2] px; measured shares — panel 1: GND 49.5, PET 26.8, COP 4.3,
VIO 10.4, LIT 6.9, CYN 2.1 %; panel 4: GND 49.1, PET 15.1, COP 2.6, VIO 13.6,
LIT 19.5, CYN 0.04 %. **`#11151E` rebalanced 64.5 % (rejected draft) → 49.1 %,
within 0.4 pt of panel 1's own measured 49.5 %**: the storyboard's ≈40 % plus
"rising toward the edges (lights out)" and the "through black" transition are
carried by the measured 77 % `#11151E` outer band (outer 20 % of area), pure
dark corners, the quiet caption/SFX zones and the remaining edge gutter, at a
total just like panel 1's night tilt. Readability confirmed numerically for
both plates: at a 1280×720 downscale the panel-4 glasses keep 1861 lens pixels
(panel 1: 118 — same feature, larger by shot) and the 3 px crack survives as
101 line blocks (≈2 px); grayscale luminance pairs (lens/face 75, face/hair
113, shell plate/joint gap 188, jacket/shirt 48, rack light/dead rack 157)
all exceed 40 points, so glasses, face, hand and the three dying lights read
in one second in colour and grayscale. Deviations from the storyboard
estimates are shape-driven, not palette drift: COP is skin and fingertip wear
only (8 % assumes bare skin area the LIT lenses, GND fringe and PET shadow
side of a close-up do not leave; panel 1's 4.3 % included desk copper), LIT
runs high because "a big metal hand fills the frame" (shell plates per the
storyboard wording), VIO covers the fogged dark left side.

**Originality/licence:** original scene and original brute-hand silhouette
(same `#CAD5CF`/`#23525B`-style shell family as the later torn arm), no
third-party characters, logos, product designs or brand names.
CC BY-SA 4.0 (see `LICENSE-ASSETS.md`).

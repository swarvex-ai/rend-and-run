# PROVENANCE: intro comic panel 05 "Factory floor"

**Asset:** `game/assets/comic/intro_panel_05_art.png`: 1920x1080, 8-bit sRGB PNG (RGB, no alpha, `sRGB` chunk), art only, no letters or readable signs. The PNG is a normal binary file in the working tree; whether it is stored through Git LFS is decided by `.gitattributes` at commit time, not by this patch.
**Licence:** CC BY-SA 4.0 (see `LICENSE-ASSETS.md`).
**Author:** swarvex contributor agent (Claude Sonnet 5.5) for the Rend&Run team.
**Tool:** Python 3 standard library only; `render_panel_05.py` in this folder is the source. `python3 -I render_panel_05.py` rewrites the PNG deterministically and prints the palette report. No image-generation model, no third-party imagery.
**Date:** 2026-11-27 (rework of the first submission; the figure, the torn arm, the floor and the crack were redrawn).

**References:** `docs/design/comic/style-guide-variant-2.md`; `docs/design/comic/intro-storyboard.md` (panel 5, continuity); `docs/design/comic/intro-script-variant-1.md`; `docs/asset-src/hero_portrait.jpg` (glasses, fringe, open jacket); `game/assets/comic/intro_panel_01_art.png` and `asset_library/comic/intro/panel_01_v2/render_panel_01.py` (Rend's head and glasses construction, reused at 1.3x).

**Content:** Rend lies on the factory floor on his side, head raised, reaching arm about three heads long (shoulder to fist), fist closed around the shoulder end of a torn humanoid arm. The arm has a clear upper arm, elbow, forearm and hand in light steel with petrol shadow, a severed shoulder cap with an `#11151E` cavity and `#B77850` coils, and a dark status ring. Above, a gantry carries head-down humanoid shells at three depths, all unpowered (dark chest rings, blank sensor slot, generic design). Floor plates converge on one vanishing point at the right (x 1500, y 540); low housings and far violet depth with a thin cyan terminal strip sit behind.

**Palette check (script output):** six of the eight values are used (`#11151E`, `#23525B`, `#B77850`, `#51436E`, `#CAD5CF`, `#62D6CC`); no `#F2B05E`, no `#992D3C`, no blood. Line weights are limited to 8/4/3/2 px by the `seg()` helper.

**Glasses crack:** one 3 px `#11151E` fracture on the viewer-left lens only, entering at the outer frame edge and leaving at the top edge, clear of the pupil. It is drawn from the storyboard text (panel 4: "a single 3 px fracture across the left lens, starting at the frame edge"). `intro_panel_04_art.png` is not in the repo, so the path could not be compared with the panel 4 image; the lead should confirm it against panel 4 when that lands.

**Visual checks done by the author (image viewed):** full frame at 1920x1080; 4x crop of the head (crack clearly visible, lens about 57 px wide); side-by-side with panel 1 at 50 % (same flat palette, contour weight, head and glasses construction, open petrol jacket, copper skin). Rend, the arm and the grip read as separate silhouettes; the arm is light steel against violet floor so it holds in grayscale. Known limit: the PA caption box (x 924, y 864) will overlap the lowest part of the fist and floor shadow, and the legs leave the frame at the left edge.

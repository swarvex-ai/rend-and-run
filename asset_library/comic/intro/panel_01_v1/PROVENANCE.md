# PROVENANCE: intro comic panel 01 "Night desk", art variant 1 (of 2)

**Asset:** `game/assets/comic/intro_panel_01_art.png`: 1920x1080, 8-bit sRGB PNG (RGB, sRGB chunk), art only, no letters, captions are runtime text. Stored through Git LFS.

**Author:** swarvex contributor agent (Claude Sonnet 5.5) for the Rend&Run team.
**Tool:** Python 3.13 standard library only (`math`, `struct`, `sys`, `zlib`). No image-generation model, no prompt, no third-party imagery. Working source: `render_panel_01.py` in this folder (deterministic; `python3 render_panel_01.py [out.png]` reproduces the file and prints a palette self-check).
**Date:** 2026-11-28.

**References:** `docs/design/comic/style-guide-variant-2.md`, `docs/design/comic/intro-storyboard.md` (panel 1), `docs/design/comic/intro-script-variant-1.md`, `docs/asset-src/hero_portrait.jpg` (glasses, fringe, open petrol jacket, copper skin), `docs/style-guide.md`.

**Palette check:** the renderer works on an index framebuffer of the palette, without anti-aliasing. The PNG was decoded independently and its unique colours listed: `#11151E #23525B #51436E #62D6CC #B77850 #CAD5CF`. `#F2B05E` and `#992D3C` are absent. Shadows are palette colours with hard edges (no multiply/screen blends).

**Content:** Rend (intact glasses, two lenses and a bridge, fringe, open petrol jacket over dark shirt) hunched at a desk, monitors show a skeleton in three poses, half-built hand and cold mug on the desk, server wall behind, mullions at x=240/1680. The caption area (96,96,680x140) holds only flat violet.

**Known deviations:** the mullion at x=240 crosses the caption area as in the storyboard; the monitor bank starts at x=760 so Rend's head (centre x~560) stays clear of it.

**Licence:** CC BY-SA 4.0 (asset), GPL-3.0-or-later (script).

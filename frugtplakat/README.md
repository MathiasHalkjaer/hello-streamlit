# Årets frugt og bær

Build the poster (PDF 50x70 cm, A2, A3 + PNG) into `out/`:

    python3 poster.py && node render.js

Needs Playwright with Chromium. Font: Figtree (OFL, see fonts/LICENSE).

## Actual-size season poster

    pip install shapely && python3 natur.py && node natur.js

Fonts: Familjen Grotesk (OFL).

## Drejeskiven (turning poster), print files

    pip install shapely fonttools brotli uharfbuzz reportlab pypdf pillow
    python3 drejeskive/build.py

Two 50x70 cm sheets in CMYK (FOGRA39), 3 mm bleed, text as outlines. Sheet 2 exists in a cut-it-yourself
version and one with a `CutContour` spot colour for die or digital cutting. Files starting with `_` are RGB
soft proofs. The ICC profile is FOGRA39L from the colord project. Font: Unbounded (OFL).

With vegetables: `python3 drejeskive/build.py groent` writes to `drejeskive/out/groent`. The layout is stored in
`layout-groent.json`; delete it to search for a new one. `check.py` compares every window with the season lists of
the source poster and checks spacing. Vegetable art is in `veg.py`.

# GTU Social Post Recreations

Recreations of Grant Thornton Uganda (GTU) social media post layouts, built with **HTML + inline CSS only** (no external dependencies). Each file is a standalone page using placeholder text and empty image wrappers so you can drop in real copy and photos.

## Brand colors used
- `#4F2D7F` — Main Color 1 (purple)
- `#A06DFF` — lighter variant
- `#2B144D` — darker variant
- `#FFFFFF` — Main Color 2
- `#F5F3F2` — darker variant
- Accents: red `#E53935`, orange `#FB8C00`, green `#7CB342`, yellow `#FFD600`

Backgrounds use the **Primary Color Bg Images** (Mobius swirls) at low opacity with `mix-blend-mode: soft-light` so they stay subtle behind the content.

## Files

| File | Layout | Size |
|------|--------|------|
| `social-media-post-square.html` | Employee celebration (green ribbon tab, purple circle, person on right) | 1080×1080 |
| `social-media-post-square-1.html` | Call for Entries (header, eligibility, bottom orange dates bar, graduates frame) | 1080×1080 |
| `social-media-post-square-2.html` | Gratitude quote card (purple bg, green quotes, circular person frame) | 1080×1080 |
| `social-media-post-square-3.html` | Corporate Sports Gala (header, games list, date box, location, sports gear, bottom bar) | 1080×1080 |
| `social-media-post-rectangle-horizontal.html` | CSR quote (diagonal purple/white split, quote left, person right) | 1200×628 |
| `social-media-post-rectangle-verticle.html` | We Moved. Come Visit! (top building photo, purple info block, footer) | 1080×1350 |

Every image area is an empty wrapper (e.g. `[ PERSON IMAGE ]`) with reserved space — replace with real images as needed.

## Playwright visual comparison

`compare_playwright.py` — Python/Playwright script that screenshots each reference JPG and its HTML recreation at identical viewport sizes, computes a mean absolute pixel difference, and saves side-by-side diff images.

Run it:
```bash
pip install playwright
playwright install chromium
py compare_playwright.py
```

Outputs live in `comparison/`:
- `*-reference.png` — screenshot of the original JPG
- `*-recreation.png` — screenshot of the HTML recreation
- `*-diff.png` — pixel-difference side-by-side (reference | recreation | diff)

Mean absolute difference (lower = closer match):
- square-celebration: 129.89
- square-entries: 109.32
- square-quote: 86.09
- square-sports: 62.74
- horizontal-csr: 127.60
- vertical-moved: 117.87

Scores are moderately high because recreations use placeholder image boxes and placeholder text; re-run after swapping in real assets to see scores drop.

## How to use
Open any `.html` file directly in a browser. Edit the bracketed placeholders (`[ ... ]`) and replace the empty image wrappers with your actual images.

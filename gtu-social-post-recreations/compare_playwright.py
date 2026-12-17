"""
Playwright (Python) visual comparison script.
Compares each reference JPG against its HTML recreation:
  - Screenshots both at identical viewport sizes
  - Computes a pixel-level difference metric
  - Saves reference, recreation, and a diff image side-by-side

Run:
    py compare_playwright.py
    (or) C:\...\python.exe compare_playwright.py
"""

import asyncio
import os
import sys
from pathlib import Path

from playwright.async_api import async_playwright

try:
    from PIL import Image, ImageChops, ImageStat
    PIL_OK = True
except Exception:
    PIL_OK = False

ROOT = Path(r"C:\Users\madhav.trivedi\Downloads\Brand Assets")
REF = ROOT / "Grant_Thornton-Uganda" / "references"
OUT = ROOT / "comparison"
OUT.mkdir(parents=True, exist_ok=True)

# [reference jpg, html file, output name, viewport width, viewport height]
PAIRS = [
    (REF / "social-media-post-square.jpg",
     ROOT / "social-media-post-square.html",
     "square-celebration", 1080, 1080),
    (REF / "social-media-post-square-1.jpg",
     ROOT / "social-media-post-square-1.html",
     "square-entries", 1080, 1080),
    (REF / "social-media-post-square-2.jpg",
     ROOT / "social-media-post-square-2.html",
     "square-quote", 1080, 1080),
    (REF / "social-media-post-square-3.jpg",
     ROOT / "social-media-post-square-3.html",
     "square-sports", 1080, 1080),
    (REF / "social-media-post-rectangle-horizontal.jpg",
     ROOT / "social-media-post-rectangle-horizontal.html",
     "horizontal-csr", 1200, 628),
    (REF / "social-media-post-rectangle-verticle.jpg",
     ROOT / "social-media-post-rectangle-verticle.html",
     "vertical-moved", 1080, 1350),
]


def image_diff(ref_path, rec_path, diff_path):
    """Compute mean absolute difference between two images."""
    if not PIL_OK:
        return None
    ref = Image.open(ref_path).convert("RGB")
    rec = Image.open(rec_path).convert("RGB")
    # Resize recreation to match reference dimensions exactly
    rec = rec.resize(ref.size, Image.LANCZOS)
    diff = ImageChops.difference(ref, rec)
    stat = ImageStat.Stat(diff)
    # mean absolute difference across R,G,B channels
    mad = sum(stat.mean) / 3.0
    # save diff image (enhance so it's visible)
    extrema = diff.getextrema()
    max_val = max(max(e) for e in extrema) or 1
    scale = 255.0 / max_val
    diff_enhanced = ImageChops.multiply(diff, Image.new("RGB", diff.size, (int(min(255, scale*255)),)*3))
    diff_enhanced = diff.resize(ref.size)  # keep same size for side-by-side
    # Actually build a proper side-by-side: ref | rec | diff
    sidebyside = Image.new("RGB", (ref.width * 3, ref.height), "white")
    sidebyside.paste(ref, (0, 0))
    sidebyside.paste(rec, (ref.width, 0))
    sidebyside.paste(diff_enhanced, (ref.width * 2, 0))
    sidebyside.save(diff_path)
    return round(mad, 2)


async def main():
    if not PIL_OK:
        print("NOTE: Pillow not installed (pip install pillow). Diff metric will be skipped.")

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        results = []
        for ref_img, html_file, name, w, h in PAIRS:
            ref_exists = ref_img.exists()
            html_exists = html_file.exists()
            if not ref_exists:
                print(f"SKIP {name}: reference missing {ref_img}")
                continue
            if not html_exists:
                print(f"SKIP {name}: html missing {html_file}")
                continue

            # screenshot reference image
            await page.goto(f"file:///{ref_img}", wait_until="load")
            await page.set_viewport_size({"width": w, "height": h})
            ref_shot = OUT / f"{name}-reference.png"
            await page.screenshot(path=str(ref_shot), full_page=False)

            # screenshot html recreation
            await page.goto(f"file:///{html_file}", wait_until="load")
            await page.set_viewport_size({"width": w, "height": h})
            rec_shot = OUT / f"{name}-recreation.png"
            await page.screenshot(path=str(rec_shot), full_page=False)

            mad = None
            if PIL_OK:
                mad = image_diff(ref_shot, rec_shot, OUT / f"{name}-diff.png")

            results.append((name, w, h, mad))
            print(f"OK {name}: {w}x{h} | mean abs diff = {mad}" + ("" if PIL_OK else " (PIL not installed)"))

        await browser.close()

    print("\nDone. Files in:", OUT)
    for name, w, h, mad in results:
        print(f"  {name}: reference.png, recreation.png" + (f", diff.png (MAD={mad})" if mad is not None else ""))


if __name__ == "__main__":
    asyncio.run(main())

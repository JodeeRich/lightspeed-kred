#!/usr/bin/env python3
"""
Capture HotGarage.Kred website screenshots and download key image assets.
Uses Playwright sync API with a headless Chromium browser.
"""

import os
import urllib.request
import ssl
from playwright.sync_api import sync_playwright

REFERENCE_DIR = "/Users/johnrich/Claude Cowork Root/Agentic HotGarage Landing Page/lightspeed-kred/reference"

ASSETS = {
    "hotgarage-logo.webp": "https://imgcdn2-bd3.kxcdn.com/web/files/693329a8741ba1b49cf2e488/1765755097891_hotgarage-icon.png?width=800&format=webp",
    "door-v1.jpg": "https://510411.fs1.hubspotusercontent-na1.net/hubfs/510411/door-v1.jpg",
}


def download_assets():
    """Download image assets into the reference folder."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    for filename, url in ASSETS.items():
        dest = os.path.join(REFERENCE_DIR, filename)
        print(f"  Downloading {filename} ...")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
                data = resp.read()
            with open(dest, "wb") as f:
                f.write(data)
            print(f"    -> Saved {dest} ({len(data):,} bytes)")
        except Exception as e:
            print(f"    !! Failed to download {filename}: {e}")


def capture_screenshots():
    """Launch headless browser, navigate to HotGarage, and take screenshots."""
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=2,  # Retina-quality captures
        )
        page = context.new_page()

        print("  Navigating to https://hotgarage.kred ...")
        # Use 'load' instead of 'networkidle' — the page may have persistent
        # network activity (analytics beacons, websockets, etc.) that prevent
        # networkidle from ever resolving.
        page.goto("https://hotgarage.kred", wait_until="load", timeout=60000)

        # Give JS rendering, lazy images, and animations time to settle
        print("  Waiting for page content to render ...")
        page.wait_for_timeout(8000)

        # Scroll down slowly to trigger any lazy-loaded images, then back up
        page.evaluate("""
            async () => {
                const delay = ms => new Promise(r => setTimeout(r, ms));
                const step = window.innerHeight;
                const max = document.body.scrollHeight;
                for (let y = 0; y <= max; y += step) {
                    window.scrollTo(0, y);
                    await delay(300);
                }
                // scroll back to top
                window.scrollTo(0, 0);
            }
        """)
        page.wait_for_timeout(3000)

        # --- Full-page screenshot ---
        fullpage_path = os.path.join(REFERENCE_DIR, "hotgarage-fullpage.png")
        print("  Taking full-page screenshot ...")
        page.screenshot(path=fullpage_path, full_page=True)
        size = os.path.getsize(fullpage_path)
        print(f"    -> Saved {fullpage_path} ({size:,} bytes)")

        # --- Hero / viewport-only screenshot ---
        hero_path = os.path.join(REFERENCE_DIR, "hotgarage-hero-viewport.png")
        print("  Taking viewport (hero section) screenshot ...")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        page.screenshot(path=hero_path, full_page=False)
        size = os.path.getsize(hero_path)
        print(f"    -> Saved {hero_path} ({size:,} bytes)")

        # Print page title for confirmation
        title = page.title()
        print(f"  Page title: \"{title}\"")

        browser.close()


if __name__ == "__main__":
    print("=" * 60)
    print("HotGarage.Kred Website Capture")
    print("=" * 60)

    print("\n[1/2] Capturing screenshots ...")
    capture_screenshots()

    print("\n[2/2] Downloading image assets ...")
    download_assets()

    print("\nDone. All files saved to:")
    print(f"  {REFERENCE_DIR}")
    print()
    for f in sorted(os.listdir(REFERENCE_DIR)):
        fpath = os.path.join(REFERENCE_DIR, f)
        if os.path.isfile(fpath) and f.endswith((".png", ".jpg", ".webp")):
            print(f"  {f:40s} {os.path.getsize(fpath):>12,} bytes")

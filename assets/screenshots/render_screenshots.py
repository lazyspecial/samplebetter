"""Render the 3 screenshot HTML files to PNG using Playwright."""
import sys
import pathlib
from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).parent

SCREENSHOTS = [
    ("screenshot_1_detecting.html", "screenshot_1_detecting.png"),
    ("screenshot_2_free_upgrade.html", "screenshot_2_free_upgrade.png"),
    ("screenshot_3_pro_expanded.html", "screenshot_3_pro_expanded.png"),
]

def render():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for html_name, png_name in SCREENSHOTS:
            html_path = BASE / html_name
            png_path = BASE / png_name
            url = html_path.as_uri()
            print(f"Rendering {html_name} ...", end=" ", flush=True)
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.goto(url, wait_until="networkidle")
            page.screenshot(path=str(png_path), full_page=False)
            page.close()
            size_kb = png_path.stat().st_size // 1024
            print(f"done ({size_kb} KB) -> {png_name}")
        browser.close()
    print("All screenshots rendered.")

if __name__ == "__main__":
    render()

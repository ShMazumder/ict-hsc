#!/usr/bin/env python3
"""Render standalone SVG or HTML files to crisp PNG using Playwright Chromium."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def render(src_path: str, out_path: str, width: int, height: int, scale: int = 1):
    src = Path(src_path).resolve()
    out = Path(out_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        if src.suffix.lower() == ".svg":
            svg_text = src.read_text(encoding="utf-8")
            html = (
                "<!DOCTYPE html><html><head><meta charset='utf-8'>"
                "<style>*{margin:0;padding:0;box-sizing:border-box}"
                f"html,body{{width:{width}px;height:{height}px;overflow:hidden;background:#F8FAFC}}"
                "svg{display:block;width:100%;height:100%}</style></head>"
                f"<body>{svg_text}</body></html>"
            )
            page.set_content(html, wait_until="load")
        else:
            page.goto(src.as_uri(), wait_until="load")
        page.wait_for_timeout(150)
        page.screenshot(path=str(out), full_page=False)
        browser.close()
    print(f"Rendered: {out} ({width*scale}x{height*scale})")


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: render.py <src.svg|html> <out.png> <width> <height> [scale]")
        sys.exit(1)
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 1)

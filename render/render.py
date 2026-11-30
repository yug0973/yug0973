"""Renders a page in render/ frame by frame into an animated WebP in assets/.

    python render/render.py hero --frames 96 --fps 24
    python render/render.py hero --still 0.25      # one frame, to check

three.js comes from a local install (THREE_DIR, by default the proving-ground
checkout next to this repo); nothing is added to this repository's deps.
"""
from __future__ import annotations

import argparse
import io
import mimetypes
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
THREE = Path(os.environ.get("THREE_DIR", HERE.parent.parent / "proving-ground" / "node_modules" / "three"))
ORIGIN = "http://render.local"


def serve(route):
    path = route.request.url[len(ORIGIN):].split("?")[0]
    file = THREE / path[len("/three/"):] if path.startswith("/three/") else HERE / path.lstrip("/")
    if not file.is_file():
        return route.fulfill(status=404, body="")
    ctype = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    if file.suffix == ".js":
        ctype = "text/javascript"
    route.fulfill(status=200, body=file.read_bytes(), headers={"content-type": ctype})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--frames", type=int, default=96)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--still", type=float)
    ap.add_argument("--quality", type=int, default=82)
    ap.add_argument("--out")
    ap.add_argument("--selector", default="#stage")
    ap.add_argument("--query", default="", help="e.g. n=2")
    ap.add_argument("--scale", type=float, default=1.0, help="device pixel ratio for sharper frames")
    a = ap.parse_args()

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=a.scale)
        page.on("console", lambda m: print("page:", m.text) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: print("page error:", e))
        page.route(f"{ORIGIN}/**", serve)
        page.goto(f"{ORIGIN}/{a.page}.html" + (f"?{a.query}" if a.query else ""))
        page.wait_for_function("window.ready === true", timeout=120_000)
        stage = page.locator(a.selector)
        phases = [a.still] if a.still is not None else [i / a.frames for i in range(a.frames)]
        frames = []
        for i, ph in enumerate(phases):
            page.evaluate(f"window.renderFrame({ph})")
            frames.append(Image.open(io.BytesIO(stage.screenshot())).convert("RGB"))
            if i % 12 == 0:
                print(f"frame {i + 1}/{len(phases)}")
        browser.close()

    if a.still is not None:
        out = Path(a.out or HERE / f"{a.page}-still.png")
        frames[0].save(out)
    else:
        out = Path(a.out or ASSETS / f"{a.page}.webp")
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=round(1000 / a.fps), loop=0,
                       quality=a.quality, method=6)
    print(f"{out.name}: {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()

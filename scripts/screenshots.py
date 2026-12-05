#!/usr/bin/env python3
"""Take screenshots of the built page, so you can look at the film and every section before you publish.

    pip install playwright && playwright install chromium     (once)
    python3 build.py
    python3 scripts/screenshots.py                            # dist/index.html -> out/screenshots/
    python3 scripts/screenshots.py --size 390x844             # a phone
    python3 scripts/screenshots.py --html dist/index.html --out out/shots --size 1440x900

It saves five frames of the film (start, middle, and the whiteboard at the end) and one picture of each section, then prints
any console errors and whether the page is wider than the window. Set CHROME_PATH to use a Chrome you already have.
"""
import argparse
import os
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--html", default=os.path.join(root, "dist", "index.html"))
    ap.add_argument("--out", default=os.path.join(root, "out", "screenshots"))
    ap.add_argument("--size", default="1440x900", help="WIDTHxHEIGHT of the window (default 1440x900)")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("This script needs Playwright:  pip install playwright && playwright install chromium", file=sys.stderr)
        return 2
    if not os.path.isfile(a.html):
        print(f"Cannot find {a.html}. Run  python3 build.py  first.", file=sys.stderr)
        return 2
    w, h = (int(n) for n in a.size.lower().split("x"))
    os.makedirs(a.out, exist_ok=True)
    logs = []
    with sync_playwright() as pw:
        kw = {"args": ["--no-sandbox", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--allow-file-access-from-files"]}
        if os.environ.get("CHROME_PATH"):
            kw["executable_path"] = os.environ["CHROME_PATH"]
        b = pw.chromium.launch(**kw)
        mobile = w < 500
        pg = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=mobile, has_touch=mobile).new_page()
        pg.on("console", lambda m: logs.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: logs.append(f"page error: {e}"))
        pg.goto("file://" + os.path.abspath(a.html))
        pg.wait_for_timeout(2200)
        for p in (0.0, 0.30, 0.52, 0.70, 0.86):                     # the film, by scroll position from 0 to 1
            pg.evaluate(f"PJTour.snap({p})")
            for _ in range(30):                                      # wait for the camera to arrive
                pg.wait_for_timeout(200)
                if abs(pg.evaluate("PJTour.p()") - p) < .004:
                    break
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(a.out, f"film-{int(p * 100):02d}.png"))
        pg.evaluate("PJTour.snap(1)")
        pg.wait_for_timeout(1500)
        for sec in ("top", "subject", "cases", "case-002", "case-003", "toolkit", "evidence", "palace", "contact"):
            y = pg.evaluate(f"(()=>{{const e=document.getElementById('{sec}');return e?e.getBoundingClientRect().top+scrollY-60:0}})()")
            cur = pg.evaluate("scrollY")
            for s in range(1, 7):                                    # scroll in steps, like a reader does
                pg.evaluate(f"window.scrollTo(0,{cur + (y - cur) * s / 6})")
                pg.wait_for_timeout(100)
            pg.wait_for_timeout(1300)
            pg.screenshot(path=os.path.join(a.out, f"{sec}.png"))
        wide = pg.evaluate("document.documentElement.scrollWidth > innerWidth")
        b.close()
    real = [l for l in logs if "ERR_" not in l]       # stats.json cannot load from file:// and is not a real problem
    print(f"saved 14 pictures to {a.out}")
    print("page wider than the window:", "YES, something overflows" if wide else "no")
    print("console:", real or "clean")
    return 1 if (wide or real) else 0


if __name__ == "__main__":
    sys.exit(main())

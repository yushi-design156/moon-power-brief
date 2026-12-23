#!/usr/bin/env python3
"""6 宽度溢出 + 控制台报错 + 全页截图。
用法: python3 scripts/qa.py http://localhost:8000
通过标准: 6 行全部 overflow=0px 且 console_errors=0
"""
import sys, os
from playwright.sync_api import sync_playwright

WIDTHS = [320, 375, 390, 768, 1024, 1440]
os.makedirs("shots", exist_ok=True)
url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w in WIDTHS:
        pg = b.new_page(viewport={"width": w, "height": 800})
        errs = []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        pg.goto(url, wait_until="networkidle")
        over = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        ok = (over <= 0 and len(errs) == 0)
        bad += 0 if ok else 1
        print(f"{w:>4}px overflow={over}px console_errors={len(errs)} {'PASS' if ok else 'FAIL'}")
        pg.screenshot(path=f"shots/{w}.png", full_page=True)
        pg.close()
    b.close()
sys.exit(1 if bad else 0)

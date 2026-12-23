#!/usr/bin/env python3
"""axe-core 无障碍扫描（浅色 + 深色，桌面 + 手机）。用法: python3 scripts/axe_check.py http://localhost:8000"""
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
axe = open("node_modules/axe-core/axe.min.js", encoding="utf-8").read()
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for theme in ("light", "dark"):
        for w in (1280, 375):
            ctx = b.new_context(viewport={"width": w, "height": 800})
            ctx.add_init_script("localStorage.setItem('theme', '%s')" % theme)
            pg = ctx.new_page()
            pg.goto(url, wait_until="networkidle")
            pg.add_script_tag(content=axe)
            res = pg.evaluate("async () => await axe.run(document, {resultTypes:['violations']})")
            v = res["violations"]
            ser = [x for x in v if x.get("impact") in ("critical", "serious")]
            bad += len(ser)
            print(f"[{theme} {w}px] violations={len(v)} critical/serious={len(ser)}")
            for x in v:
                print("  -", x.get("impact"), x["id"], "|", x["nodes"][0]["target"], "|", x["help"])
            ctx.close()
    b.close()
sys.exit(1 if bad else 0)

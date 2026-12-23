#!/usr/bin/env python3
"""键盘 / 减弱动效 / 主题持久化 / 移动菜单 / 手风琴 / 控制台报错 行为检查。
用法: python3 scripts/checks.py http://localhost:8000"""
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""))
    if not ok:
        fails.append(name)


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")

    # A. 减弱动效：不加 motion 类、三段全部可见、运行中动画为 0
    ctx = b.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.goto(url, wait_until="networkidle")
    has_motion = pg.evaluate("document.documentElement.classList.contains('motion')")
    running = pg.evaluate("document.getAnimations().filter(a => a.playState === 'running').length")
    vis = pg.evaluate("Array.from(document.querySelectorAll('#story .state')).filter(s => { const c = getComputedStyle(s); return c.visibility !== 'hidden' && parseFloat(c.opacity) > 0.99 }).length")
    check("reduced-motion: no .motion class", has_motion is False)
    check("reduced-motion: running animations == 0", running == 0, running)
    check("reduced-motion: 3 states visible", vis == 3, vis)
    check("reduced-motion: 0 console errors", len(errs) == 0, errs)
    ctx.close()

    # B. 键盘：Tab 到主题按钮 → Enter 切换 → 刷新保留
    ctx = b.new_context(viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    focused = None
    for _ in range(20):
        pg.keyboard.press("Tab")
        focused = pg.evaluate("document.activeElement && document.activeElement.id")
        if focused == "theme":
            break
    check("keyboard: Tab reaches #theme", focused == "theme", focused)
    before = pg.evaluate("document.documentElement.dataset.theme")
    pg.keyboard.press("Enter")
    after = pg.evaluate("document.documentElement.dataset.theme")
    pressed = pg.evaluate("document.getElementById('theme').getAttribute('aria-pressed')")
    check("keyboard: Enter toggles theme", before != after, f"{before}->{after}")
    check("aria-pressed synced", pressed == ("true" if after == "dark" else "false"), pressed)
    pg.reload(wait_until="networkidle")
    check("theme persists after reload", pg.evaluate("document.documentElement.dataset.theme") == after)
    ctx.close()

    # C. 手风琴：Enter 打开，aria-expanded + hidden 同步
    ctx = b.new_context(viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    pg.focus("#a1b")
    pg.keyboard.press("Enter")
    exp = pg.evaluate("document.getElementById('a1b').getAttribute('aria-expanded')")
    hid = pg.evaluate("document.getElementById('a1').hidden")
    check("accordion: Enter opens (aria-expanded=true, hidden=false)", exp == "true" and hid is False, f"{exp}/{hid}")
    pg.keyboard.press("Enter")
    exp = pg.evaluate("document.getElementById('a1b').getAttribute('aria-expanded')")
    hid = pg.evaluate("document.getElementById('a1').hidden")
    check("accordion: Enter closes", exp == "false" and hid is True, f"{exp}/{hid}")
    ctx.close()

    # D. 移动菜单（375px）：打开 → Escape 关闭并把焦点还给按钮
    ctx = b.new_context(viewport={"width": 375, "height": 800})
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    pg.focus("#menuBtn")
    pg.keyboard.press("Enter")
    opened = pg.evaluate("document.getElementById('nav').classList.contains('open')")
    check("menu: opens at 375px", opened)
    pg.keyboard.press("Escape")
    closed = pg.evaluate("!document.getElementById('nav').classList.contains('open')")
    focus_back = pg.evaluate("document.activeElement && document.activeElement.id") == "menuBtn"
    check("menu: Escape closes", closed)
    check("menu: focus returns to #menuBtn", focus_back)
    ctx.close()

    # E. 滚动叙事（允许动效时）：motion 类启用、GSAP 时间线存在、滚动到中段时第二段成为当前
    ctx = b.new_context(viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    check("motion: .motion class added", pg.evaluate("document.documentElement.classList.contains('motion')"))
    check("motion: ScrollTrigger loaded", pg.evaluate("!!window.ScrollTrigger"))
    pg.evaluate("(() => { const s = document.querySelector('#story'); const span = s.offsetHeight - innerHeight; window.scrollTo(0, s.offsetTop + span * 0.5); })()")
    pg.wait_for_timeout(600)
    label = pg.evaluate("document.getElementById('stepLabel').textContent")
    op1 = pg.evaluate("parseFloat(getComputedStyle(document.querySelectorAll('#story .state')[1]).opacity)")
    check("motion: mid-scroll shows state 2", label.startswith("2") and op1 > 0.5, f"label={label} opacity={op1:.2f}")
    # F. 连点两次主题按钮：状态回到起点，aria-pressed 一致
    t0 = pg.evaluate("document.documentElement.dataset.theme")
    pg.evaluate("document.getElementById('theme').click(); document.getElementById('theme').click()")
    t1 = pg.evaluate("document.documentElement.dataset.theme")
    check("rapid double-toggle: state consistent", t0 == t1, f"{t0}->{t1}")
    ctx.close()

    # G. 禁用 JS：三段数字 + 正文仍可读
    ctx = b.new_context(viewport={"width": 1280, "height": 800}, java_script_enabled=False)
    pg = ctx.new_page()
    pg.goto(url, wait_until="load")
    html = pg.content()
    check("js-disabled: all 3 story states in HTML", html.count('class="state"') == 3)
    check("js-disabled: hero headline present", "1.91 吨" in html and "15.55 吨" in html)
    ctx.close()

    b.close()

print("TOTAL FAILS:", len(fails))
sys.exit(1 if fails else 0)

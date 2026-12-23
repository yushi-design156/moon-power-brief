#!/usr/bin/env python3
"""滚动叙事性能探针（4x CPU 降速）：连续滚过 #story 2.5 秒，统计主线程占用、帧率、长任务。
帧率不作绝对门槛：本机 headless Chrome 的 rAF 在 20–37Hz 抖动（实测）。
门槛：>50ms 长任务 = 0，主线程 TaskDuration 占比 < 50%。
用法: python3 scripts/perf_scroll.py http://localhost:8000 [throttle=4]"""
import sys, time
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
rate = int(sys.argv[2]) if len(sys.argv) > 2 else 4

SCROLL_JS = """() => new Promise(res => {
  const s = document.querySelector('#story');
  const span = s.offsetHeight - innerHeight;
  const t0 = performance.now(), dur = 2500;
  let frames = 0;
  const f = () => {
    frames++;
    const p = Math.min(1, (performance.now() - t0) / dur);
    window.scrollTo(0, s.offsetTop + span * p);
    if (p < 1) requestAnimationFrame(f); else res({ ms: performance.now() - t0, frames });
  };
  requestAnimationFrame(f);
})"""


def metrics(cdp):
    m = {x["name"]: x["value"] for x in cdp.send("Performance.getMetrics")["metrics"]}
    return m.get("TaskDuration", 0.0), m.get("ScriptDuration", 0.0), m.get("LayoutDuration", 0.0)


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send("Performance.enable")
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": max(1, rate)})
    pg.goto(url, wait_until="networkidle")
    pg.evaluate("window.__lt=[]; new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(e.duration))).observe({entryTypes:['longtask']})")
    t0, s0, l0 = metrics(cdp)
    r = pg.evaluate(SCROLL_JS)
    t1, s1, l1 = metrics(cdp)
    lt = pg.evaluate("window.__lt")
    wall = r["ms"] / 1000.0
    busy, script, layout = (t1 - t0) / wall, (s1 - s0) / wall, (l1 - l0) / wall
    fps = r["frames"] / wall
    long50 = [x for x in lt if x > 50]
    print(f"fps={fps:.1f} main_thread_busy={busy*100:.0f}% script={script*100:.0f}% layout={layout*100:.0f}% long_tasks_gt50={len(long50)} max={max(lt) if lt else 0:.0f}ms")
    ok = len(long50) == 0 and busy < 0.5
    print("PASS" if ok else "FAIL")
    b.close()
sys.exit(0 if ok else 1)

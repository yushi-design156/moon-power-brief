#!/usr/bin/env python3
"""滚动叙事性能探针：4x CPU 降速下滚过 #story，统计长任务与帧率。
注意：本机 headless Chrome 的 rAF 被压到约 23Hz（空闲基线实测），所以帧率门槛
用「滚动时帧率 >= 空闲基线 * 0.9」判定，而不是绝对 55fps。
用法: python3 scripts/perf_scroll.py http://localhost:8000 [throttle=4]"""
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
rate = int(sys.argv[2]) if len(sys.argv) > 2 else 4

IDLE_FPS_JS = """() => new Promise(res => { let n=0, t0=performance.now();
  const f=()=>{ n++; if(performance.now()-t0<1500) requestAnimationFrame(f); else res(n/((performance.now()-t0)/1000)); };
  requestAnimationFrame(f); })"""

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": max(1, rate)})
    pg.goto(url, wait_until="networkidle")
    idle_fps = pg.evaluate(IDLE_FPS_JS)
    pg.evaluate("""() => {
      window.__lt = []; window.__frames = 0; window.__t0 = performance.now();
      new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(e.duration))).observe({entryTypes: ['longtask']});
      const tick = () => { window.__frames++; requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    }""")
    top, h = pg.evaluate("(() => { const s = document.querySelector('#story'); return [s.offsetTop, s.offsetHeight]; })()")
    steps = 60
    for i in range(steps + 1):
        pg.evaluate("y => window.scrollTo(0, y)", top + (h - 844) * i / steps)
        pg.wait_for_timeout(40)
    pg.wait_for_timeout(200)
    r = pg.evaluate("({lt: window.__lt, frames: window.__frames, dt: performance.now() - window.__t0})")
    lt = r["lt"]
    fps = r["frames"] / (r["dt"] / 1000.0)
    long_gt50 = [x for x in lt if x > 50]
    print(f"idle_fps={idle_fps:.1f} scroll_fps={fps:.1f} ratio={fps/idle_fps:.2f} long_tasks={len(lt)} max_long_task={max(lt) if lt else 0:.0f}ms")
    ok = fps >= idle_fps * 0.9 and len(long_gt50) == 0
    print("PASS" if ok else "FAIL")
    b.close()
sys.exit(0 if ok else 1)

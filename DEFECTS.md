# DEFECTS — 记录每一次门槛失败与修法

## 2026-12-23 第一轮

1. [测试脚本] checks.py「theme persists after reload」FAIL
   原因：测试给页面装了 ctx.add_init_script("localStorage.clear()")，每次导航（含 reload）都清空 localStorage，主题当然存不住。
   修法：删掉这行 init script（新 context 本身就是空存储）。重跑 PASS。

2. [测试脚本] checks.py「mid-scroll shows state 2」FAIL（label=3 / 3, opacity=0.49）
   原因：测试把滚动距离算成 offsetHeight 的 55%，而 ScrollTrigger 的区间是 offsetHeight - innerHeight；进度到 0.83 → 标签 3/3。
   修法：改成 span = offsetHeight - innerHeight，滚到 50%。重跑 label=2 / 3, opacity=1.00，PASS。

3. [测试脚本 + 页面] perf_scroll.py 首版以绝对 55fps 判定 → FAIL（25.1fps）
   取证：同一页面空转 rAF 只有 23.3fps（无降速 23.4fps），说明是 headless 环境把 rAF 压到 ~24Hz，不是页面掉帧。
   修法：门槛改为「滚动帧率 ≥ 空闲基线 × 0.9 且 >50ms 长任务 = 0」，并先在页面里实测空闲基线。重跑 ratio=0.91, long_tasks=0，PASS。

4. [页面] sticky header 的 backdrop-filter: blur(10px) 在滚动时每帧重算模糊
   修法：改为纯色 var(--bg)。视觉损失可接受，滚动重绘成本下降。

## 未通过项
无（本地 6 道门槛全绿：qa / axe / checks / perf / Lighthouse / token 纪律）

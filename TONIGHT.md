# 今晚 2 小时（14:00 → 16:00）— webcraft-sprint Day 1 上半场

目标：tokens.css + index.html 骨架 + 手写主题切换，qa.py 6 宽度全 PASS。
不碰：GSAP、参考站、新依赖、React。

## 步骤
- [ ] 0–5m  终端 A: `cd ~/Projects/webcraft-sprint && python3 -m http.server 8000`
- [ ] 5–15m 写 tokens.css（≤25 个变量，见聊天记录块）
- [ ] 15–55m 写 index.html（header + hero + 1 个 3 卡 section + footer；颜色间距全用 var()）
- [ ] 55–95m 写 app.js 主题切换 + [data-theme="dark"] 只覆盖 color token
- [ ] 95–115m 终端 B: `python3 scripts/qa.py http://localhost:8000` → 6 行 PASS；非 0 修溢出
- [ ] 115–120m `git init && git add -A && git commit -m "day1: tokens + skeleton + theme toggle"`，DEFECTS.md 记一行

## 今晚过关线（3 条）
1. qa.py 6 个宽度 overflow=0px、console_errors=0
2. 主题切换可 Tab 到、Enter 切换、刷新后保留
3. tokens.css 之外 0 个裸 hex 颜色

## 明天接续
上午 2–3h 补：可访问 accordion（aria-expanded）+ 移动菜单 + Lighthouse 移动端 Perf≥90/A11y≥95 → Day 1 门槛 6/6，再进 Day 2。

# 月面供电笔记 · moon-power-brief

一个纯 HTML/CSS/JS 的单页数据解释页：用 lunar-power 的 30 天逐时模拟，回答「在月球养 4 个人，要往月球送几吨」。
数字全部来自 lunar-power v0.4 实测，本仓库只做呈现，不新增任何数字。

- 线上地址：https://yushi-design156.github.io/moon-power-brief/
- 源码：https://github.com/yushi-design156/moon-power-brief
- 数据源：https://yushi-design156.github.io/lunar-power/

## 三组数字
- 20 kWe 裂变堆 → 4 人 · 1.91 吨 · 520 万美元；第 5 个人开始停电
- 40 kWe 裂变堆 → 8 人 · 3.83 吨 · 1040 万美元；20 kWe 核堆 + 光伏混合方案 15.95 吨
- 纯光伏 → 4 人 · 15.55 吨（超过 15 吨着陆器上限；是核堆的 8.1 倍运输质量）

## 文件
- tokens.css：21 个自定义属性（4 色 + 4 字号 + 8 间距 + 3 尺寸 + 2 动效），深色只覆盖 4 个颜色
- tokens.json：同值的 W3C DTCG 变量文件（给设计工具 / agent 读）
- style.css：所有规则只用变量，0 裸 hex、0 裸字号
- index.html：语义化结构；无 JS 时三段叙事纵向排开、全文可读
- app.js：主题切换（localStorage 持久化）、手风琴、移动菜单（Escape + 焦点归还）、复制引用 toast、GSAP 滚动叙事
- vendor/：gsap 3.15.1 + ScrollTrigger，本地加载
- scripts/：qa.py（6 宽度溢出 + console 报错）、axe_check.py（浅/深 × 1280/375）、checks.py（键盘/减弱动效/主题/菜单/手风琴/滚动）、perf_scroll.py（4x CPU 降速滚动帧率 + 长任务）
- BRIEF.md / DEFECTS.md

## 实测（本地 http://localhost:8000，2026-12-23）
| 门槛 | 结果 |
|---|---|
| qa.py 6 宽度 | 320/375/390/768/1024/1440 全部 overflow=0px, console_errors=0, exit 0 |
| axe 浅/深 × 1280/375 | 4 组 violations=0 |
| checks.py | 19 项全 PASS，TOTAL FAILS 0 |
| Lighthouse 移动端 ×3 | Perf 98/98/98 · A11y 100 · BP 100 · SEO 100 · LCP 1845/1808/1836ms · CLS 0.000 · TBT 0ms |
| 滚动段 4x CPU | 连续滚 2.5s：main_thread_busy=1% · long_tasks(>50ms)=0 · fps 17–40（headless 环境抖动，只记录不设阈值） |
| JS 体积 gz | gsap 28,510 + ScrollTrigger 18,018 + app.js 1,518 = 48 KB（≤150KB） |
| 字体 | 0 个外部字体（系统字体栈） |
| token 纪律 | 21 个唯一自定义属性，每个总引用 ≥2；index.html/app.js/style.css 0 裸 hex、0 裸 font-size |

## 线上实测（https://yushi-design156.github.io/moon-power-brief/ ，2026-12-23）
| 门槛 | 结果 |
|---|---|
| curl -I | HTTP/2 200，server: GitHub.com |
| 部署一致性 | 线上 index.html / app.js 的 sha256 前 16 位与本地完全一致 |
| qa.py 6 宽度 | 320/375/390/768/1024/1440 全部 overflow=0px, console_errors=0, exit 0 |
| axe 浅/深 × 1280/375 | 4 组 violations=0 |
| checks.py | 19 项全 PASS，TOTAL FAILS 0 |
| 滚动段 4x CPU | fps=24.8 · main_thread_busy=0% · long_tasks(>50ms)=0 |
| Lighthouse 移动端 ×3 | Perf 100/100/100 · A11y 100 · BP 100 · SEO 100 · LCP 930/930/1027ms · CLS 0.000 · TBT 0ms |

## 复跑
```
python3 -m http.server 8000
python3 scripts/qa.py http://localhost:8000
python3 scripts/axe_check.py http://localhost:8000
python3 scripts/checks.py http://localhost:8000
python3 scripts/perf_scroll.py http://localhost:8000 4
npx lighthouse http://localhost:8000 --form-factor=mobile --only-categories=performance,accessibility,best-practices,seo --output=json --output-path=shots/lh.json --chrome-flags="--headless=new --no-sandbox"
```

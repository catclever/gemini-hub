---
id: fix_browser_hole_frosted_glass_transparency_082
title: 修复右侧开启网页时主聊天区毛玻璃失效与打孔死黑覆盖层问题
status: completed
priority: high
tags:
- ui
- frosted-glass
- browser-hole
- css
session: 9121fe6d-93bf-4b57-83c0-aa3e25a6da14
---

## 任务背景与根因定位
用户反馈在右侧打开网页 (`browser-hole`, `WebContentsView`) 时，左侧主聊天区的毛玻璃失效并被蒙上一层黑色。
经深度探测 Antigravity (`compiled_tailwind.css`) 与 Electron 多层窗口架构，发现：
1. **打孔透明化透传机制**：当右侧开启网页时，Antigravity 原生样式会对所有打孔祖先 (`.browser-hole-ancestor` 即 `.agy-shell`) 注入 `background-color: transparent !important;`，导致原本由 `.agy-shell` 全屏承载的 65% 主题色磨砂滤镜被强行抽干；
2. **打孔死黑覆盖机制**：Antigravity 原生样式为防止非网页区纯透明看到底层黑色窗体，试图向 `.browser-hole-opaque`、`[data-pane-id]`、`[data-split-sash]` 强制注入 `var(--background)` 与 `var(--shell-canvas)` (即 `#070708` 纯死黑)；
3. **Anti-Stacking 剥离副作用**：此前样式将 `.browser-hole-opaque` 误置于 Section 4 全透明剥离区并施加了 `backdrop-filter: none !important;`，导致打孔状态下左侧既无背景色又无模糊滤镜，彻底丢失毛玻璃质感。

## 解决方案
1. **打孔补偿机制 (Section 3.1)**：新增专属规则，当 `body[data-has-browser-hole="true"]` 时，由最外层的 `.browser-hole-opaque:not(.browser-hole-opaque *):not([data-has-browser-hole="true"])` 独家接管左侧聊天区，注入 65% 主题色与 `backdrop-filter: blur(12px) !important;`；
2. **反套娃剥离 (Section 4)**：确保 `.browser-hole-opaque` 内部嵌套子元素 (`.browser-hole-opaque .browser-hole-opaque`、`[data-main-content-body]`、`[data-main-content-header]`、`[data-testid="conversation-view"]`) 保持 100% 透明，杜绝二次叠加死黑；
3. **死黑彻底粉碎**：将 Antigravity 原生在打孔模式下注入给 `[data-split-panes]`、`[data-split-sash]`、`[data-pane-id]` 等容器的 `var(--shell-canvas)` 与 `var(--background)` 覆盖层全部重置为 `transparent !important`。

## 验证结论
### 双轨验收标准 (Dual-Track Standard)
1. **质量验证 (Quality Verification)**：
   - 通过 CDP 探测端口 9222 执行实时双态样式巡检 (`node debug_probe.js --eval`)：
     - 常态 (无打孔): `shell` 具备 `color(srgb ... / 0.65) | blur(12px)`，`outerOpaque` 为 `rgba(0, 0, 0, 0) | none`；
     - 打孔态 (`data-has-browser-hole="true"`): `shell` 背景被原生透明化，但 `outerOpaque` 瞬时接管并生效 `color(srgb 0.027451 0.027451 0.0313726 / 0.65) | blur(12px)`，内部 `innerOpaque` 严格保持 `rgba(0, 0, 0, 0) | none`，完美实现零叠黑、不断层毛玻璃。
2. **交付链路 (Delivery Trace)**：
   - 生产环境同步：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/background.js` (已热重载生效)
   - Git 仓库同步：`/Users/kael/Projects/antigravity-leviosa/web/background.js` (diff 为 0)
   - Commit SHA: `c9a6e01` (`fix(ui): restore frosted glass and eliminate dead black in browser hole mode`)
   - 远程推送：已成功推送到 `github.com/catclever/antigravity-leviosa.git:main`。

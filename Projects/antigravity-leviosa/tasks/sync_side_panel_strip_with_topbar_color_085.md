---
id: sync_side_panel_strip_with_topbar_color_085
title: 修复右侧面板标签栏未同步全局顶栏主题色问题
status: completed
priority: high
tags:
- ui
- topbar
- theme-color
- color-sync
session: 9121fe6d-93bf-4b57-83c0-aa3e25a6da14
---

## 任务背景与根因定位
用户反馈右侧标签栏条目（`[data-side-panel-strip="true"]`）没有被正确上色。
经 CDP 实时探查与代码回溯发现：
1. 上一轮为满足“浏览器组件背景轻透毛玻璃”需求时，将 `#root [data-side-panel-strip]` 误归入了 Section 3.2 浏览器内容组件的 45% 背景磨砂规则中（应用了 `var(--my-custom-theme-color, #070708)` 暗黑底色混合）；
2. 实际上，`[data-side-panel-strip]`（高度 40px，带有 `app-region: drag`）在视觉架构上与左侧主标题栏属于同一条水平顶栏（Titlebar），应当同步全局项目主题色（`var(--topbar-bg-color)`，如绿色/粉色/蓝色）而非暗黑色壁纸底色。

## 解决方案
1. **剥离标签栏与内容组件**：在 `web/background.js` 中将 `[data-side-panel-strip]` 从暗色 45% 混合中剔除，保持仅对真正的浏览器导航条（`[data-testid="builtin-browser-pane"] > div:first-child`）与新建标签页应用 45% 毛玻璃；
2. **顶栏颜色统一联动 (Section 3.3)**：在 `web/background.js` 新增 Section 3.3，将 `#root [data-side-panel-strip]` 显式绑定至 `var(--topbar-bg-color, transparent) !important` 和 `var(--topbar-text-color, inherit) !important`；
3. **顶栏选择器补全**：在 `web/topbar_color.js` 的特征选择器中正式纳入 `div[data-side-panel-strip]` 与 `[data-side-panel-strip]`，确保项目切换时双侧顶栏瞬时无缝换色。

## 验证结论
### 双轨验收标准 (Dual-Track Standard)
1. **质量验证 (Quality Verification)**：
   - CDP 9222 实时探查：
     - `leftTitlebarBg`: `color(srgb 0.298039 0.603922 0.164706 / 0.9)`
     - `stripBg`: `color(srgb 0.298039 0.603922 0.164706 / 0.9)`
     - `stripColor`: `rgb(229, 231, 235)`
     - `isEqual`: `true`（双侧完全同色、同饱和度、同透明度）。
2. **交付链路 (Delivery Trace)**：
   - 生产环境同步：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/background.js` 与 `web/topbar_color.js` (已热重载生效)
   - Git 源码库同步：`/Users/kael/Projects/antigravity-leviosa/web/background.js` 与 `web/topbar_color.js` (diff 0)
   - Commit SHA: `dc6453c` (`fix(ui): synchronize side-panel-strip color with global topbar theme`)
   - 远程推送：已成功推送到 `github.com/catclever/antigravity-leviosa.git:main`。
